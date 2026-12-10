eBPF: do filtro de pacotes ao superpoder do kernel
Estudando Cilium, eu travei no eBPF. Todo mundo fala dele, mas eu queria entender de verdade o que ele é. Então fui perguntando, uma dúvida puxando a outra. Este post é essa conversa, com as minhas perguntas e as respostas que me fizeram entender.
"eBPF são programas que rodam no kernel? Como assim?"
São, mas não do jeito que a gente imagina um programa. Um servidor web, por exemplo, fica rodando o tempo todo em user space e pede coisas ao kernel. O eBPF é o contrário: você escreve um trecho pequeno de código e diz ao kernel "execute isto toda vez que acontecer tal evento".
Esse evento pode ser um pacote chegando na placa de rede, uma chamada open ou uma conexão TCP sendo aberta. O programa fica parado, o evento acontece, ele roda por microssegundos, decide alguma coisa e termina. Esses pontos onde ele se pendura se chamam hooks.
Pensa numa regra de e-mail: "se chegar mensagem de fulano, mova para a pasta X". Você não roda um programa inteiro dentro do servidor de e-mail. Só pendura uma regrinha num evento.
"E eu posso rodar qualquer programa lá?"
Não, e essa é justamente a graça. Antes de carregar qualquer programa, o kernel passa ele por um verifier. Ele confere se o programa sempre termina, se só acessa memória válida e se só chama funções autorizadas.
Então nada de banco de dados ou script qualquer ali dentro. É lógica pequena e específica: filtrar, contar, redirecionar, registrar.
"O verifier é o quê? Um comando que eu rodo para testar?"
Essa eu achei que fosse um comando, mas não é. O verifier é uma parte do próprio kernel e roda sozinho na hora em que você tenta carregar o programa.
E ele não testa se o seu programa funciona. Ele só garante que o programa não vai quebrar o kernel. Loop infinito? Recusado. Loop com limite é aceito: o que importa é provar que sempre termina.
"Tem como ignorar o verifier?"
Não, nem como root. Todo programa eBPF passa por ele, e não existe flag para pular. Quem quer rodar código no kernel sem checagem nenhuma só tem um caminho: escrever um módulo de kernel.
"E esse código é escrito em quê?"
Normalmente num C restrito, mas também dá para usar Rust ou ferramentas de mais alto nível, como o bpftrace. O fluxo fica assim:
1.  Você escreve o programa.
2.  O compilador (o clang, por exemplo) gera bytecode eBPF.
3.  Você entrega esse bytecode ao kernel, que roda o verifier automaticamente.
4.  Passou? O JIT transforma o bytecode em código nativo, para ganhar desempenho, e o programa é preso ao hook.
5.  Para conversar com o mundo de fora, ele usa os BPF maps, estruturas de dados compartilhadas com as aplicações.
E tudo isso sem reboot. Dá para carregar, atualizar e remover a qualquer momento.
"Por que não usar um módulo de kernel, então?"
Minha primeira reação foi: "mas os módulos já estão lá, carregados pelo sistema, então esse argumento é balela". Só que são duas comparações diferentes.
A pergunta não é se o eBPF é melhor que um módulo pronto, como o netfilter, que faz o iptables funcionar. A pergunta é: se eu quiser colocar uma lógica nova minha dentro do kernel, como faço?
Em teoria, daria para escrever um módulo de kernel que fizesse tudo o que o Cilium faz. O preço é alto. O módulo roda com privilégio total e sem verificação, então qualquer bug derruba a máquina inteira. Além disso, muitas vezes ele precisa ser recompilado para cada versão de kernel. Imagina manter isso em milhares de servidores com distribuições diferentes.
O eBPF troca liberdade por segurança. Você aceita as regras do verifier e, em troca, não trava o kernel, não precisa de build por versão e não precisa de reboot.
No fim, cheguei a esta definição: o eBPF é uma alternativa aos módulos de kernel que permite estender o kernel com programas específicos e seguros, aprovados pelo verifier e acionados por eventos do kernel.
"eBPF significa Extended Berkeley Packet Filter, certo?"
Certo. Mas hoje a própria comunidade nem trata mais o nome como sigla, porque ele faz muito mais do que filtrar pacotes. O nome ficou por razão histórica.
"Então ele nasceu para rotear tráfego?"
Quase. Ele nasceu para filtrar, não para rotear. Parece a mesma coisa, mas não é. Filtrar é escolher quais pacotes passam ou quais você quer ver. Rotear é decidir para onde cada pacote vai.
"Ele nasceu para ser um firewall?"
Nem isso. O BPF original, de 1992, servia para captura de pacotes em ferramentas como o tcpdump. Você dizia "me mostre só os pacotes da porta 80", e o kernel copiava só esses para a ferramenta. Era para observar, não para bloquear.
Aqui eu fiz uma ligação que achei bonita: ele nasceu para plugar ferramentas que observam o tráfego. É exatamente nessa linha que o Hubble, do Cilium, trabalha hoje, usando eBPF para enxergar os fluxos.
"E quando ele passou a tomar decisões?"
Em 2014, por volta do kernel Linux 3.18, veio a versão estendida, o eBPF. Ele ganhou os mapas, o verifier e novos hooks. A partir daí deixou de só observar e passou a agir: descartar, modificar, redirecionar pacotes e, sim, decidir roteamento.
"E quando ele deixou de ser só uma ferramenta de rede?"
Logo no começo. O eBPF já nasceu pensado como uma máquina de uso geral dentro do kernel. Por volta de 2015, no kernel 4.1, ele passou a se prender aos kprobes e conseguia rastrear praticamente qualquer função do kernel, não só pacotes. Depois vieram os tracepoints, os hooks de cgroup e, mais tarde, os hooks de segurança.
As versões de kernel e os anos citados são aproximados.
"E na rede, onde exatamente ele age?"
Em pontos diferentes do caminho do pacote.
O mais cedo é o XDP, dentro do driver da placa de rede, antes da pilha de rede do kernel. É ótimo para descartar ou redirecionar pacotes muito rápido, como na mitigação de DDoS.
Aí eu perguntei: "mas driver tem hook?" Tem, e é exatamente isso que "o driver ter suporte a XDP" significa: o driver ganhou um ponto de parada que chama o programa antes de entregar o pacote ao kernel. Sem esse suporte, existe o modo genérico, que roda o mesmo programa um pouco depois. E há o modo offload, que roda no chip de placas especiais, as SmartNICs.
Sem XDP, o próximo ponto é o TC (traffic control), já com o pacote montado pelo kernel e funcionando na entrada e na saída. Lá em cima, perto da aplicação, ficam os hooks de socket, como o do connect. O Cilium usa esse hook num truque esperto: quando um pod conecta no IP de um Service, o eBPF já troca o destino pelo IP do pod real ali mesmo.
"E por que isso é melhor que iptables?"
Por estrutura. O iptables avalia as regras em sequência, então fica mais lento quanto mais regras existem. O eBPF guarda o estado em mapas de hash, com busca em tempo praticamente constante. Com poucas regras os dois se parecem. Em escala, a diferença aparece.
"E fora de rede, dá para usar em quê?"
Em muita coisa:
• Observabilidade: com o bpftrace, você descobre em tempo real quais arquivos um processo está abrindo, ou quanto tempo cada leitura de disco leva, sem mexer na aplicação.
• Segurança: o Tetragon e o Falco vigiam syscalls. Se um container tenta ler o /etc/shadow ou abrir um shell suspeito, eles alertam ou matam o processo na hora.
• Desempenho: profilers como o Parca mostram onde a CPU gasta tempo em todas as aplicações do servidor, com custo muito baixo.
O que ficou para mim
O eBPF começou, em 1992, como um filtro para ferramentas de captura observarem pacotes. Em 2014 ganhou mapas, verifier e novos hooks, e passou a agir. Logo depois deixou de ser só rede. Hoje é a forma segura e dinâmica de programar o próprio kernel, por trás de projetos como Cilium, Hubble, Tetragon, Falco e Parca.
Se você também travou no eBPF, minha dica é fazer como eu: ir perguntando, uma dúvida puxando a outra.