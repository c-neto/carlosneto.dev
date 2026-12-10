# O ciclo de vida de um pacote num cluster Kubernetes com Cilium

Estou estudando para a CCA (Cilium Certified Associate). E um dos desafios, como em todas as certificações que venho fazendo a caminho do Golden Kubestronaut, é compreender o que é, para que serve e qual problema resolve cada uma das tecnologias que estou estudando.

Com o Cilium não é diferente. E uma das partes mais delicadas da compreensão, e também das mais importantes, é entender qual é o ciclo de vida de um pacote entre a origem e o destino em um cluster Kubernetes que tem o Cilium instalado.

De forma prática, tem muita coisa envolvida, que num primeiro momento parece complexa. Mas, quebrada em partes, começa a ficar um pouco mais simples.

## O cenário

Vamos partir de um cenário em que eu tenho uma aplicação chamada frontend, e ela quer enviar um pacote para a aplicação backend. Para facilitar, vamos entender que as duas aplicações estão rodando em nodes distintos: o frontend é um pod rodando no Node 1, e o backend é um pod rodando no Node 2. Em cada pod, a aplicação roda em um container.

O pacote nasce no frontend.

No código-fonte do frontend, a conexão não está apontada para o IP do pod do backend. Ela está apontada para o Service do Kubernetes (o `kind: Service`) que fica na frente do backend. Antes de qualquer pacote sair, o CoreDNS traduz o nome desse Service para o IP dele, o ClusterIP. Ou seja: nesse momento, eu tenho somente o IP do Service. Não é o IP do pod.

A pergunta é: como esse IP de Service vai virar o IP do pod que está rodando a aplicação backend lá no Node 2? E é aí que a gente vai aprofundar a compreensão para entender de fato o caminho do pacote entre a origem e o destino num cenário com Cilium.

## Node 1: o pacote sai do frontend

Nesse momento a gente só está falando do Node 1.

O pacote sai da interface de rede do container do frontend (a `eth0` do pod) e vai para a outra ponta, que é a interface de comunicação entre o container e o Node 1. As duas pontas formam um cabo virtual, o par veth, e a ponta que fica no node se chama `lxc` (o nome dela começa com `lxc`).

Essa interface é gerenciada pelo Cilium e nasce junto com cada pod: quando um pod é criado, o Cilium cria o par veth dele. Lembrando que o Cilium consegue criar essas interfaces porque roda com privilégios elevados (root) no node.

E o que essa interface faz? Nela fica pendurado (hookado) um programa eBPF. Esse programa consulta os BPF maps, que são espaços na memória do kernel. Quem preenche esses mapas é o agent do Cilium, o DaemonSet que roda em cada node: ele escuta o kube-apiserver e sabe quais Services existem e quais pods estão por trás de cada um. O programa eBPF só lê esses mapas.

Então, quando o pacote chega na lxc com o IP do Service como destino, o eBPF faz três coisas. Primeiro, consulta o mapa de Services (é o que aparece no `cilium-dbg service list`), escolhe um dos pods de backend e troca o IP do Service pelo IP desse pod. Isso é um DNAT. Depois, anota essa troca no conntrack, para a resposta conseguir voltar (falo disso no fim). Por último, consulta o mapa `cilium_ipcache` e pergunta: esse IP de pod está em qual node do cluster? A resposta é: no Node 2.

Lembrando que o IP do pod é um IP interno do cluster, que a rede física não conhece. Já o IP do node, aí sim, é o IP de rede.

E aqui tem um detalhe importante: o IP do node não entra no pacote. Dentro do kernel, todo pacote de rede, independentemente do protocolo que está saindo da aplicação, já é representado por uma estrutura chamada skb (socket buffer). Ela tem os bytes do pacote mais uma ficha de metadados que o kernel usa internamente. O eBPF só anota nessa ficha o IP do Node 2 como destino do túnel. O pacote em si continua com os IPs de pod.

## Node 1: a cilium_vxlan embrulha o pacote

Depois disso, o eBPF encaminha o pacote para outra interface gerenciada pelo Cilium, a `cilium_vxlan`. O que ela faz? Ela lê o metadado da ficha e encapsula o pacote. Aí é diferente: ela pega mesmo o pacote original, inteiro, e coloca dentro de um outro pacote, com novos cabeçalhos de endereçamento por fora. Nesses cabeçalhos vão o IP do Node 1 como origem, o IP do Node 2 como destino e o protocolo UDP na porta 8472, que é a porta em que o túnel VXLAN do Cilium escuta no Node 2.

Então, o que a gente tem aqui é um pacote encapsulado: por fora, o endereçamento dos nodes; por dentro, o pacote original do frontend, intacto.

Aí ele vai para a `eth0` do Node 1. A eth0 não faz nada de especial: ela só pega aquilo e manda pela rede física, até chegar ao Node 2.

## Node 2: o pacote chega

O Node 2 recebe o pacote na `eth0` e vê que ele tem o IP do próprio Node 2 e a porta UDP 8472. Aí o kernel fala: opa, quem escuta essa porta é o túnel VXLAN do Cilium. E decide enviar esse pacote para a `cilium_vxlan` do Node 2.

A cilium_vxlan do Node 2 pega aquele pacote e tira o envelope. Aí aparece o pacote original do frontend, com o IP do pod de destino. Em seguida roda o eBPF preso nela, que faz duas coisas. Primeiro, confere a política: a identidade de quem enviou viaja no cabeçalho do VXLAN, e o eBPF verifica se essa identidade pode falar com o backend naquela porta. Se não puder, o pacote é descartado ali mesmo. Depois, ele consulta o mapa `cilium_lxc` e descobre qual lxc leva ao pod de backend.

Aí ele manda o pacote para aquela lxc. A lxc do backend não roda eBPF nesse momento: o pacote já está resolvido, então ela só faz papel de cabo. Pelo par veth, o pacote chega na eth0 do pod e, finalmente, na aplicação backend.

E tudo isso só funciona porque, lá na origem, o eBPF do Node 1 sabia o IP do pod de destino. Ele sabia porque o agent do Cilium está sempre escutando o API server e mantém os BPF maps atualizados.

## A volta: o conntrack

Essa parte é muito importante.

Lembra que, na ida, o eBPF só trocou o destino, do IP do Service para o IP do pod de backend? A origem continuou sendo o IP real do frontend. Então o backend, que não sabe nada de Service, responde direto para o IP do frontend, com o próprio IP como origem.

Só que o frontend mandou o pacote para o IP do Service. Se a resposta chegasse com o IP do pod de backend como origem, o TCP do frontend não reconheceria a resposta e a descartaria.

É aí que entra o conntrack. Na ida, no exato momento em que trocou o IP do Service pelo IP do pod, o eBPF da lxc do frontend anotou numa tabela: esta conexão do frontend era para o Service e foi enviada para este pod. Ou seja, o conntrack é criado na origem, no eBPF da lxc do Node 1.

Na volta, o caminho é o inverso. A resposta sai do pod de backend e passa pela lxc dele, e agora sim o eBPF dessa lxc roda, porque o pacote está saindo de um pod. Ele consulta o `cilium_ipcache` e descobre que o frontend mora no Node 1. (O Node 2 também tem o seu conntrack, mas lá ele só serve para reconhecer que aquele pacote é uma resposta; a troca de IP é desfeita no Node 1.) A `cilium_vxlan` do Node 2 embrulha, e a `eth0` do Node 2 manda pela rede.

No Node 1, o pacote entra pela `eth0`, o kernel vê a porta 8472 e entrega para a `cilium_vxlan`, que tira o envelope. O eBPF da cilium_vxlan lê o conntrack, acha a conexão e troca a origem: sai o IP do pod de backend, entra o IP do Service. Depois consulta o `cilium_lxc` para achar a lxc do frontend. Na volta, a lxc do frontend não roda eBPF: é só cabo. O pacote chega na eth0 do pod e, para o frontend, quem respondeu foi o Service.

Então: o conntrack é criado na origem, pelo eBPF da lxc, mas na volta ele é lido pelo eBPF da cilium_vxlan. Isso funciona porque o conntrack é do node inteiro, e qualquer programa eBPF do Node 1 consegue ler.

Algumas coisas que aprendi sobre o conntrack. Ele não é só para TCP: acompanha UDP também (o DNS depende disso) e até ICMP. Ele não é um metadado do skb: o metadado do skb vive só enquanto o pacote está dentro da máquina, e o conntrack é uma tabela separada, mais um BPF map do node, que dura a conexão inteira. Ele também não faz parte do protocolo TCP nem do UDP; os protocolos nem sabem que ele existe. E ele não mantém a conexão viva, porque isso é trabalho do TCP: ele só lembra de cada conexão em andamento, para que todos os pacotes dela vão para o mesmo pod de backend e para que a resposta volte com o IP do Service.

## Dúvidas que tive no caminho

**Se o frontend já sabe o IP, por que tudo isso está acontecendo?**

Porque ele só sabe o IP do Service, e esse IP não pertence a ninguém: nenhum pod nem placa de rede tem esse endereço. É um IP virtual, um apelido para o grupo de pods. Alguém precisa trocar o apelido por um pod de verdade, e quem faz isso é o eBPF na lxc.

**Se o eBPF na lxc já descobre o IP do pod e o IP do node, por que ele mesmo não embrulha o pacote?**

Por divisão de trabalho. O kernel já tem um motor de túnel VXLAN pronto e testado. O eBPF preenche a etiqueta (a anotação na ficha do skb), e a `cilium_vxlan` faz a embalagem.

**Essa anotação com o IP do node faz parte do TCP?**

Não. Ela fica na ficha do skb, que é interna do kernel. Quando o pacote sai pela placa, só os bytes vão; a ficha fica para trás.

**Mesmo com o container falando TCP, entre os nodes o envelope é UDP? E se der problema no pacote?**

Sim. O TCP do container vai intacto dentro do envelope UDP e continua garantindo a entrega de ponta a ponta: se um envelope se perder, o TCP do frontend percebe a falta de confirmação e reenvia. No UDP, cada pacote chega inteiro ou não chega, e, se vier corrompido, as verificações (inclusive a do próprio TCP de dentro) detectam. Se o envelope também fosse TCP, seriam dois TCPs reenviando a mesma coisa, um dentro do outro, e a conexão ficaria lenta.

**E se outro programa tentar escutar na mesma porta 8472 do node?**

O kernel recusa, porque a porta já está ocupada pelo túnel do Cilium. Esse conflito aparece de verdade quando dois CNIs fazem túnel no mesmo node, como numa migração de Flannel para Cilium: o Flannel também usa a 8472, e por isso o Cilium permite mudar a porta do túnel (`tunnelPort`). Pensando em segurança: criar uma interface virtual exige privilégio de administrador de rede no node, e quem já tem root no node não precisa de truque nenhum, porque já enxerga o tráfego daquele node. O risco real é outro: o envelope VXLAN viaja sem criptografia. Para isso existe a criptografia do Cilium, com IPsec ou WireGuard.

## Resumo do caminho

```text
IDA: frontend (Node 1) -> backend (Node 2)

Node 1  frontend (eth0 do pod) --par veth--> lxc
        eBPF na lxc: IP do Service -> IP do pod (DNAT)
                     anota a troca no conntrack
                     cilium_ipcache: o pod está no Node 2
        --> cilium_vxlan: embrulha (UDP 8472, Node 1 -> Node 2)
        --> eth0 do Node 1 --> rede física

Node 2  eth0 --> cilium_vxlan: tira o envelope
        eBPF: confere a política pela identidade
              cilium_lxc: qual lxc leva ao backend
        --> lxc (só cabo) --par veth--> backend (eth0 do pod)

VOLTA: backend (Node 2) -> frontend (Node 1)

Node 2  backend --> lxc (eBPF roda: pacote saindo do pod)
        --> cilium_vxlan: embrulha --> eth0 --> rede física

Node 1  eth0 --> cilium_vxlan: tira o envelope
        eBPF: lê o conntrack e troca a origem (IP do pod -> IP do Service)
              cilium_lxc: qual lxc leva ao frontend
        --> lxc (só cabo) --> frontend: "quem respondeu foi o Service"
```

> Esse é o fluxo simplificado do modo de encapsulamento (VXLAN), que é o padrão do Cilium. Os detalhes mudam com a configuração: por exemplo, com o kube-proxy replacement, o Cilium pode trocar o IP do Service já no momento em que a aplicação abre a conexão.

## Referências

- [Packet Walk – Prep Course Cilium Certified Associate (CCA), KodeKloud](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Packet-Walk/page)
- [Documentação do Cilium](https://docs.cilium.io/)