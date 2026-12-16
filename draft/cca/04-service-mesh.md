# CCA · Domínio 4: Service Mesh (16%)

> Conceitos de mesh, sidecar vs sidecarless, Ingress, Gateway API, políticas no tráfego de entrada, criptografia e mTLS.

## Resumo

**O que é um service mesh.** Uma **camada de infraestrutura** que oferece gestão de tráfego, segurança e observabilidade sem mexer no código da aplicação. Normalmente tem proxies no caminho do tráfego mais um control plane que os configura (no Istio, o istiod). Exemplos: Istio, Linkerd, Consul.

**Sidecar vs sidecarless.**
- **Sidecar**: um proxy por pod. Desvantagens: recurso por pod, um salto de rede extra (latência), corrida de startup e configuração espalhada.
- **Cilium (sidecarless)**: L3/L4 no eBPF, sem salto extra, e L7 num **Envoy por node**, só para o tráfego que precisa. O sidecar ainda faz sentido para controle L7 bem fino por pod. O Cilium pode conviver com outro mesh (por exemplo, Cilium como CNI e Istio por cima).

**Cilium Ingress.** O Cilium é o ingress controller. Liga com `ingressController.enabled: true` e a classe é `cilium` (com `default: true`, ele assume os Ingress sem classe). Requer que o Cilium cuide das NodePorts (kube-proxy replacement). Dois modos de load balancer:
- **dedicated**: um Service LoadBalancer por Ingress (`cilium-ingress-<nome>`, no namespace do Ingress);
- **shared**: um Service só, `cilium-ingress`, no kube-system, criado ao ligar o recurso. O Envoy separa o tráfego pelo cabeçalho `Host`.

O modo padrão vai em `ingressController.loadbalancerMode` e pode ser trocado por Ingress com a anotação `ingress.cilium.io/loadbalancer-mode`. Todo tráfego de Ingress passa pelo Envoy.

**Gateway API.** É o sucessor do Ingress: tem mais tipos de match, mais protocolos, não depende de anotações e separa os papéis:
- **GatewayClass** (time de infra): no Cilium se chama `cilium` (controller `io.cilium/gateway-controller`);
- **Gateway** (operador do cluster): listeners, portas e `allowedRoutes` (Same/All/Selector; o padrão é Same);
- **HTTPRoute / GRPCRoute / TCPRoute** (dev): ligada ao Gateway pelo `parentRefs`.

Liga com `gatewayAPI.enabled: true`, mais as CRDs do Gateway API instaladas antes, mais `kubeProxyReplacement: true` (ou `nodePort.enabled: true`). Cada Gateway ganha um Service LoadBalancer `cilium-gateway-<nome>`.

**O esquema não convencional.** O Service do Gateway/Ingress **não tem selector** (tem um Endpoints fictício). Ele é só a porta de entrada: load balancer externo + NodePort. O operator gera uma **CiliumEnvoyConfig**, e o agent usa ela para programar o eBPF ("o que chegar nessa NodePort vai para o Envoy local") e mandar as rotas ao Envoy pelo **xDS**. Não existe Deployment de proxy, ao contrário de Istio, NGINX e Envoy Gateway.

**Políticas com Ingress/Gateway.** São dois pontos de controle. **Fora → Gateway**: libere `world`. **Gateway → backend**: o Envoy abre uma conexão nova com a identidade **`reserved:ingress`**, e é essa identidade que o backend enxerga, não o cliente. Se o backend tem política, ele precisa liberar `reserved:ingress`.

**Criptografia transparente.** Por padrão, o tráfego entre pods vai em texto puro. O Cilium cifra **só entre nodes** (o mesmo node não é cifrado: quem lê ali já é root).
- **IPsec**: a chave é sua, no Secret `cilium-ipsec-keys` (kube-system), e trocá-la é tarefa sua. Conferência: `cilium-dbg encrypt status`.
- **WireGuard**: o Cilium gera e distribui as chaves. Interface `cilium_wg0`, **UDP 51871**. Conferência: `cilium-dbg status | grep Encryption`.

Liga com `encryption.enabled: true` + `encryption.type: ipsec|wireguard` + restart. Em modo túnel, o pacote vai embrulhado duas vezes (VXLAN e WireGuard).

**mTLS (mutual authentication).** Prova **quem** está do outro lado. Quem cifra continua sendo o IPsec ou o WireGuard.
- **SPIFFE** = o padrão de identidade. **SPIRE** = a implementação: `spire-server` (StatefulSet, emite os **SVIDs**, certificados X.509 com ID SPIFFE) e `spire-agent` (DaemonSet), no namespace `cilium-spire`.
- Quem faz o handshake é o **agent do Cilium**, não o pod nem o Envoy.
- Fluxo: o eBPF vê a política, não acha o par na **auth table**, descarta o 1º pacote e avisa o agent. Os agents dos dois nodes se autenticam com SVIDs, e os pacotes seguintes passam.
- Ativação: `authentication.mutual.spire.enabled: true` (+ `install.enabled` opcional). A exigência vem de uma CNP com `authentication.mode: required`, e basta num sentido só.

## Cai na prova

- Sidecar = um proxy por pod. Cilium = eBPF + um Envoy por node.
- Ingress: dedicated (um LB por Ingress) vs shared (um LB só). Classe `cilium`.
- Gateway API: GatewayClass (infra) / Gateway (operador) / Route (dev). `parentRefs`, `allowedRoutes`.
- Backend atrás de Ingress/Gateway vê `reserved:ingress`, não `world`.
- IPsec: chave sua, Secret `cilium-ipsec-keys`. WireGuard: chave do Cilium, `cilium_wg0`, 51871.
- Mesmo node: sem cifra.
- mTLS: SPIFFE/SPIRE, SVID, handshake pelo agent, auth table, `authentication.mode: required`.
- Ativar o mTLS não liga ele no cluster todo: só vale onde uma política exige.

## Perguntas que eu fiz

**Quando eu crio o Gateway, nasce um Deployment para receber o tráfego?** Não. Nasce um Service LoadBalancer sem selector. Quem recebe é o Envoy de cada node.

**Se o Service não tem selector, como o pacote sabe para onde ir?** O destino não está no Service. O agent já programou, a partir da CiliumEnvoyConfig, o eBPF (desvio para o Envoy) e o Envoy (rotas). O Envoy lê o cabeçalho `Host`, casa com a HTTPRoute e abre uma conexão **nova** até um pod do Service da aplicação, que esse sim tem selector.

**O load balancer da AWS fica sem targets?** Não, no target type **instance**: os targets são os nodes, na NodePort, e todos respondem (health check ok). No target type **ip**, quebra, porque o controller pegaria o endpoint fictício.

**Todos os nodes ficam expostos?** Todos respondem na NodePort, mas, na AWS, ficam em sub-rede privada, com o security group liberando só o load balancer.

**A CiliumEnvoyConfig é lida na hora da requisição?** Não. Ela é lida antes, pelo agent, sempre que muda (uma por Gateway). Os pods do backend podem mudar sem mexer nela.

**O que vai pelo xDS?** Só L7: listeners, rotas, clusters/backends, regras HTTP e certificados TLS. L3/L4 fica nos mapas do eBPF.

**O Envoy guarda a configuração em disco?** Não, só em memória. Se reinicia, recebe tudo de novo do agent. Se o agent reinicia, no DaemonSet mode o Envoy continua com a última configuração. No modo embutido, os dois caem juntos (por isso o DaemonSet virou o padrão).

**Por que o Gateway precisa de kube-proxy replacement?** Porque só o eBPF do Cilium sabe desviar a NodePort do Service sem selector para o Envoy. A rigor, basta o Cilium cuidar das NodePorts.

**Se o backend já tem política de allow, o tráfego externo cai?** Cai, porque chega com `reserved:ingress`. Basta acrescentar essa identidade no `fromEndpoints`.

**A criptografia acontece entre o pod e o node?** Não. Do pod até a eth0 vai texto puro. A cifra é só no trecho node → node.

**Se uso WireGuard, deixo de ter VXLAN?** Depende do routing mode. Em túnel, os dois (embrulha duas vezes). Em nativo, só o WireGuard.

**Authentication required vs criptografia transparente?** A criptografia esconde o conteúdo, mas a identidade da origem vem do IP/ipcache. Com `required`, os agents conferem os certificados (SVIDs) daquelas identidades antes de liberar.

**Onde fica a root CA do SPIRE?** O spire-server cria a própria CA e distribui o trust bundle (ConfigMap `spire-bundle`). Para usar a CA da empresa: plugin UpstreamAuthority. Não cai na prova.

## Fontes

- [What is a Service Mesh](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/What-is-a-Service-Mesh/page)
- [Cilium Service Mesh vs Others](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Service-Mesh-vs-Others/page)
- [Cilium Ingress](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Ingress/page)
- [Cilium Gateway API](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Gateway-API/page)
- [Network Policies with Ingress Gateway API](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Network-Policies-with-Ingress-Gateway-API/page)
- [Cilium Encryption](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/Cilium-Encryption/page)
- [mTLS](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Service-Mesh/mTLS/page)
- [Gateway API Support – documentação do Cilium](https://docs.cilium.io/en/stable/network/servicemesh/gateway-api/gateway-api/)
