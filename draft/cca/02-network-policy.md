# CCA · Domínio 2: Network Policy (18%)

> Ler e interpretar políticas, o modelo por identidade, L3/L4 vs L7, NetworkPolicy nativa vs CiliumNetworkPolicy.

## Resumo

**Ponto de partida.** Por padrão, todo pod fala com todo pod. A política é **opt-in**: um pod que nenhuma política seleciona continua aberto. Assim que uma política seleciona o pod num sentido (ingress ou egress), só passa naquele sentido o que ela libera.

**Três recursos.**
- **NetworkPolicy** (nativa): por namespace, só L3/L4 (labels de pod, namespace, CIDR, porta).
- **CiliumNetworkPolicy (CNP)**: por namespace, com identidade, L7 (HTTP, gRPC, Kafka, DNS), FQDN, entities e deny.
- **CiliumClusterwideNetworkPolicy (CCNP)**: igual à CNP, mas vale para o cluster todo e não leva namespace no metadata.

**Limites da nativa.** Não tem L7, regra por DNS, seletor por service account, deny explícito nem escopo de cluster. Só suporta TCP, UDP e SCTP. É simples de propósito, para qualquer CNI conseguir implementar. O Cilium aplica a nativa normalmente, mas sem acrescentar nada.

**Estrutura da CNP.**
- `endpointSelector`: a quem a política se aplica (equivale ao `podSelector`).
- L3: `fromEndpoints`/`toEndpoints` (pods), `toServices`, `toCIDR`/`toCIDRSet` (com `except`), `fromEntities`/`toEntities`.
- L4: `toPorts` com `port`, `protocol` e `endPort` (intervalo).
- L7: `rules` dentro do `toPorts` (`http` com método e path, `dns` com `matchName` e `matchPattern`). Toda regra L7 exige uma porta definida.
- **Entities**: `world` (fora do cluster), `host` (o próprio node), `cluster`, `kube-apiserver`.
- **Deny**: `ingressDeny`/`egressDeny`. Deny sempre vence allow.

**DNS e FQDN.** Qualquer regra de egress bloqueia toda a saída não liberada, inclusive o DNS. Libere o kube-dns (`k8s:io.kubernetes.pod.namespace: kube-system` + `k8s:k8s-app: kube-dns`) na porta 53 com `protocol: ANY`. O `toFQDNs` só funciona se houver uma regra L7 de DNS, porque é ela que ensina ao Cilium quais IPs vieram para aquele nome. Resolver o nome não libera o acesso: o acesso precisa de outra regra (`toFQDNs` + porta).

**Outros namespaces.** O seletor só enxerga o namespace da própria política. Para outro, use o label `"k8s:io.kubernetes.pod.namespace": prod` (com aspas, por causa dos dois-pontos). Para vários namespaces, use `matchExpressions` com `operator: In`.

**Como a política vira eBPF.** O agent traduz os seletores em identidades e grava um mapa de política por endpoint (identidade + porta). O eBPF consulta esse mapa a cada pacote. Se a regra é L7, o mapa manda o tráfego para o Envoy do node.

**Policy Audit Mode.** A política é avaliada, mas nada é descartado. No Hubble, o que seria negado aparece como `AUDITED` (`policy-verdict:none`). É configuração do Cilium ou do endpoint, não da política:
- cluster todo: `policyAuditMode: true` no Helm + restart;
- um endpoint só: `cilium-dbg endpoint config <id> PolicyAuditMode=Enabled`, sem restart.

## Cai na prova

- `ingress: []` (lista vazia) = **nega tudo**. `ingress: - {}` (uma regra vazia) = **libera tudo**.
- `fromEndpoints: [{}]` = todos os pods **do mesmo namespace**, não do cluster.
- L7 só em CNP/CCNP, e sempre com porta.
- Deny vence allow. CCNP não tem namespace.
- Bloqueio L3/L4 = timeout (DROPPED). Bloqueio L7 HTTP = **403**.
- Testando com telnet: "connection refused" quer dizer que a rede deixou passar. Travado quer dizer que foi bloqueado.
- `kubectl get cnp` mostra a coluna **VALID**.
- Audit mode não protege nada.

## Perguntas que eu fiz

**Na CNP dá para usar service account e L7 juntos?** Dá. A service account entra no "quem" (label `io.cilium.k8s.policy.serviceaccount` no `fromEndpoints`), e o L7 entra no "o quê" (`rules` no `toPorts`).

**Se o CNI é o Cilium, posso usar a NetworkPolicy nativa?** Pode, e ele aplica com o mesmo eBPF e as mesmas identidades. Mas continua sem L7, DNS e service account, porque esses campos não existem nela.

**Então a diferença entre a nativa e a CNP é a identidade?** Não. As duas são aplicadas por identidade no Cilium. A diferença é o que você consegue **escrever**: a CNP tem L7, FQDN, entities, deny e versão clusterwide.

**E o Calico?** Também tem um agente por node (Felix) que escuta o API server, mas no modo padrão traduz labels em **listas de IP** no iptables. O Cilium usa número de identidade no eBPF. Proxy só é preciso para L7.

**Qual a vantagem da identidade sobre o IP?** Com 100 frontends, o Calico mantém 100 IPs na regra, em todos os nodes. O Cilium mantém uma linha (identidade X → backend). Pod novo só ganha uma entrada no ipcache.

**Posso ter Cilium sem Envoy?** Pode (`l7Proxy: false`), mas perde L7, Ingress e Gateway API.

**E política L7 com HTTPS?** O Envoy não enxerga o HTTP cifrado. Sem interceptação, sobra L4 + SNI. Com interceptação TLS (`terminatingTLS` + `originatingTLS`), o Envoy abre e fecha o TLS: `terminating` é o lado do pod (certificado assinado pela sua CA, na qual o pod precisa confiar), e `originating` é o lado do destino (CAs públicas para validar o servidor real). Isso não cai na prova.

**Com a regra 3 (filtro DNS), o pod acessa o Google?** Não. Ele só resolve o nome. Para acessar, falta uma regra de `toFQDNs` com a porta.

**`k8s:` no label é obrigatório?** Não. É o prefixo de origem (`k8s`, `container`, `reserved`). Sem ele, aceita de qualquer origem. As aspas só são necessárias por causa dos dois-pontos.

**Quem é o kube-dns?** É o nome histórico do Service e do label do DNS do cluster. Hoje quem roda é o CoreDNS, que manteve o label `k8s-app: kube-dns`.

**Onde fica registrado o que o audit mode "teria negado"?** O eBPF gera um evento de veredito, que vai ao Hubble server dentro do agent. Fica num buffer em memória: para guardar, é preciso exportar. O Envoy não participa disso.

## Fontes

- [Security Introduction](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Security-Introduction/page)
- [Network Policy Limitations](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Network-Policy-Limitations/page)
- [Cilium Network Policy](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Cilium-Network-Policy/page)
- [Demo Cilium Network Policy Part 1](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Demo-Cilium-Network-Policy-Part-1/page)
- [Demo Cilium Network Policy Part 2](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Demo-Cilium-Network-Policy-Part-2/page)
- [Policy Audit Mode](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Network-Policy/Policy-Audit-Mode/page)
