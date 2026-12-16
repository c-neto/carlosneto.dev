# CCA · Domínio 1: Architecture (20%)

> O maior domínio da prova. Cobre o papel do Cilium no Kubernetes, os componentes, IPAM, modos de roteamento, kube-proxy replacement, identidade e o caminho do pacote.

## Resumo

**Rede do Kubernetes.** O Kubernetes define as regras (todo pod fala com todo pod, Service com IP estável, NetworkPolicy), mas não implementa quase nada: quem dá IP, roteia e aplica política é o CNI. O único componente de rede "de fábrica" é o kube-proxy, que implementa Services com iptables ou IPVS. Sem CNI, os pods não ganham IP e os nodes ficam NotReady.

**O que é o Cilium.** CNI baseado em eBPF que também entrega segurança (NetworkPolicy, CiliumNetworkPolicy com L7, criptografia), observabilidade (Hubble) e service mesh sem sidecar. Segurança por **identidade** (labels), não por IP.

**Componentes.**
- **Agent**: DaemonSet, um por node. Escuta o API server, carrega os programas eBPF, escreve os mapas, cria as identidades, manda a configuração L7 ao Envoy (via xDS) e hospeda o Hubble server.
- **Operator**: Deployment (2 réplicas no exemplo). Tarefas do cluster todo: IPAM no modo cluster-pool, limpeza de identidades, CRDs, Cluster Mesh. Fica fora do caminho do tráfego.
- **eBPF datapath**: L3/L4 no kernel (roteamento, política, load balancing, NAT).
- **Envoy**: só L7. Roda em DaemonSet próprio (`cilium-envoy`, padrão atual) ou embutido no processo do agent. Nunca um por pod.
- **Hubble**: server dentro do agent (porta 4244), Relay opcional (Deployment) que junta os nodes, CLI e UI.

**IPAM.** Cada node recebe uma fatia do Pod CIDR e dá IPs aos seus pods.
- **cluster-pool** (padrão): o **operator** reparte as fatias e grava na CRD **CiliumNode**.
- **kubernetes** (host-scope): o **kube-controller-manager** reparte (`--allocate-node-cidrs`) e grava em `Node.spec.podCIDR`.
- Outros: multi-pool, CRD-backed e modos de nuvem (AWS ENI, Azure). Não troque o modo de IPAM com o cluster rodando.

**Routing modes.**
- **Encapsulamento / túnel** (padrão): o pacote do pod vai dentro de outro, com os IPs dos nodes por fora. A rede física só precisa conhecer os IPs dos nodes. VXLAN na **UDP 8472**, Geneve na **UDP 6081**. Custo: ~50 bytes de overhead (MTU menor).
- **Nativo**: sem envelope, com o IP do pod. A rede precisa ter rotas para as faixas de pods (rota estática, BGP ou `autoDirectNodeRoutes` se os nodes estão na mesma rede L2). Configuração: `routingMode: native` e `ipv4NativeRoutingCIDR`.

**Kube Proxy less.** O padrão é **conviver** com o kube-proxy (`kubeProxyReplacement: false`). Para substituir: `kubeProxyReplacement: true`, informar `k8sServiceHost` e `k8sServicePort` (sem kube-proxy, o Cilium não teria como achar o API server), apagar o DaemonSet e o ConfigMap do kube-proxy. Para conferir: `cilium-dbg status` mostra `KubeProxyReplacement: True`. Vantagem: busca em hash no eBPF, em vez da lista sequencial do iptables.

**Terminology.**
- **Endpoint**: o pod, com IP e número próprios (`cilium endpoint list`).
- **Identity**: um número por conjunto de labels, que também leva em conta o namespace, a service account e o cluster (`cilium identity list`). Muitos endpoints podem ter a mesma identidade. Pod novo com os mesmos labels ganha a mesma identidade, e a política nem muda.

**Packet Walk.** A rota padrão do pod aponta para a `cilium_host`. O pacote sai pelo par veth (eth0 no pod, `lxc...` no node), e o eBPF na lxc faz o DNAT (IP do Service → IP do pod), anota no conntrack e consulta o `cilium_ipcache` (em qual node o IP mora, e com qual identidade). Se for outro node, o pacote vai pela `cilium_vxlan` e pela `eth0`. No destino, o eBPF da `cilium_vxlan` desembrulha, confere a política e consulta o `cilium_lxc` para achar a lxc do pod. Na volta, o conntrack desfaz o NAT no node de origem.

## Cai na prova

- Agent = DaemonSet, operator = Deployment. Quem carrega o eBPF é o agent.
- Envoy = L7, eBPF = L3/L4. No Cilium, um Envoy por node.
- IPAM padrão: cluster-pool → operator → CiliumNode.
- Routing padrão: túnel VXLAN (8472). Geneve: 6081. Nativo: a rede precisa das rotas.
- `kubeProxyReplacement` vem como **false**. Para substituir, é obrigatório informar o host e a porta do API server.
- Identidade vem dos labels, não do IP.
- `cilium_lxc` = como chegar a um pod local. `cilium_ipcache` = em qual node um IP mora (e a identidade dele).

## Perguntas que eu fiz

**O Cilium é concorrente do Istio?** Só na camada de service mesh. O Istio não é CNI: precisa de um CNI por baixo, que pode ser o Cilium. Os dois podem conviver.

**O kube-proxy também resolve DNS?** Não. O kube-proxy só faz o ClusterIP chegar a um pod. Quem resolve nomes é o CoreDNS, e quem coloca o CoreDNS no `/etc/resolv.conf` do pod é o kubelet.

**O kubelet faz o quê?** Sobe os containers do pod, chama o CNI para dar rede, vigia a saúde e escreve o `resolv.conf`.

**O agent lê o etcd?** Não. Ele faz watch no **API server**. Só o API server fala com o etcd.

**Os mapas eBPF ficam em disco? E num reboot?** Ficam na memória do kernel, presos em `/sys/fs/bpf` (um sistema de arquivos "de mentira", como o `/proc`). Sobrevivem a um restart do agent, mas não a um reboot do node. Sem problema: a fonte da verdade é o API server, e o agent recria os mapas quando sobe.

**Se o agent cair, a rede para?** O tráfego que já existe continua, porque programas e mapas ficam no kernel. O que é novo para: pod novo sem rede, mudança de política não aplicada. Num reboot, o Cilium coloca um taint no node até o agent ficar pronto.

**Preciso do operator além do DaemonSet?** Sim. Ele faz o que nenhum node deveria decidir sozinho: repartir faixas de IP entre nodes, limpar identidades, ajudar no Cluster Mesh. Se cair, a rede continua, mas um node novo não ganha faixa.

**O Envoy é um sidecar do agent?** Não. Sidecar é proxy dentro do pod da aplicação. No Cilium, o Envoy é um pod próprio por node (DaemonSet `cilium-envoy`) ou um processo dentro do container do agent (modo embutido).

**O operator dá IP aos pods?** Não. Ele dá uma **faixa** a cada node, e o agent dá o IP a cada pod.

**Endpoint é igual ao EndpointSlice?** Não. O EndpointSlice lista os pods atrás de um Service. O CiliumEndpoint existe um por pod, com ou sem Service, e guarda a identidade e o estado da política.

**Por que identidade em vez de IP?** Porque os IPs mudam o tempo todo. Por IP, cada pod novo obriga a atualizar listas em todos os nodes. Por identidade, o pod novo ganha um número que já existe e a regra não muda: só entra uma linha nova no ipcache.

**A identidade decide para onde o pacote vai?** Não. Para onde vai é roteamento, pelo IP. Se pode passar é política, pela identidade. O eBPF faz as duas coisas.

**Com o túnel, por que a lxc não embrulha o pacote ela mesma?** Divisão de trabalho. O eBPF da lxc decide o destino e anota o IP do node na "ficha" do skb (metadado interno do kernel, não vai para a rede). A `cilium_vxlan` usa o motor de túnel do kernel para montar o envelope.

**Por que o envelope é UDP se a aplicação fala TCP?** O TCP do pod vai intacto dentro do UDP e continua garantindo a entrega de ponta a ponta. TCP dentro de TCP faria os dois reenviarem ao mesmo tempo.

**O conntrack é do TCP? É metadado do skb?** Nenhum dos dois. É uma tabela (mapa eBPF) do node que acompanha TCP, UDP e ICMP. É criado na ida, pelo eBPF da lxc, e lido na volta pelo eBPF da `cilium_vxlan`.

**No modo nativo o pacote sai "cru"?** Sai sem envelope, mas o eBPF continua agindo: DNAT, conntrack, política, ipcache. Só não passa pela `cilium_vxlan`.

## Fontes

- [Kubernetes Networking Overview](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Kubernetes-Networking-Overview/page)
- [Cilium Overview](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Cilium-Overview/page)
- [Architecture](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Architecture/page)
- [IP Address Management IPAM](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/IP-Address-Management-IPAM/page)
- [Routing Modes](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Routing-Modes/page)
- [Kube Proxy less](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Kube-Proxy-less/page)
- [Terminology](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Terminology/page)
- [Packet Walk](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Packet-Walk/page)
