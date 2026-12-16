# CCA · Domínio 8: BGP & External Networking (6%)

> Saída com IP fixo (Egress Gateway), IP externo para Services (LB IPAM) e como a rede aprende esses IPs (BGP e L2).

## Resumo

**Egress Gateway.** Por padrão, o pod sai para fora do cluster com SNAT para o IP **do node em que está**, e esse IP varia. O Egress Gateway faz pods escolhidos saírem sempre por um **node gateway**, com um **egress IP fixo** (bom para firewall ou parceiro com allowlist). O pacote vai pelo túnel até o node gateway, que faz o SNAT. Na volta, ele desfaz o SNAT e devolve ao pod.
- Ativação: `bpf.masquerade: true` + `kubeProxyReplacement: true` + `egressGateway.enabled: true` + restart.
- Recurso: **CiliumEgressGatewayPolicy**, com `selectors` (pods), `destinationCIDRs`, `egressGateway.nodeSelector` (label do node) e `egressGateway.egressIP` (precisa existir numa interface do node gateway; alternativa: `interface`).
- Conferência: `cilium-dbg bpf egress list`. Não há Deployment: quem trabalha é o eBPF do agent no node gateway.

**LoadBalancer IPAM.** On-premise, um Service LoadBalancer fica com `EXTERNAL-IP` em `pending` (não há controller de nuvem). O Cilium faz o papel do MetalLB: um **CiliumLoadBalancerIPPool** com `blocks` (cidr, start/stop ou IP único) e `serviceSelector` opcional. O Service continua sendo um LoadBalancer comum, e o operator coloca um IP do pool no `EXTERNAL-IP`. **Dar o IP não basta**: a rede precisa saber que ele mora no cluster.

**BGP.** Em roteamento nativo ou com IPs de LoadBalancer, o roteador precisa de rotas. O BGP é o **protocolo** (TCP 179) pelo qual os nodes avisam o roteador ("essa faixa de pods / esse IP de Service está comigo"), sem rota estática. O agent tem o BGP embutido. Ativação: `bgpControlPlane.enabled: true`. Recursos:
- **CiliumBGPClusterConfig**: quais nodes falam BGP e com qual roteador (peer);
- **CiliumBGPPeerConfig**: detalhes da sessão;
- **CiliumBGPAdvertisement**: o que anunciar (Pod CIDR, IPs de Service).

Conferência: `cilium bgp peers`, `cilium bgp routes`.

**L2 Announcement.** Quando o cliente está na **mesma rede local** (VLAN) dos nodes: um node responde ao **ARP** daquele IP com o próprio MAC. O líder por Service é escolhido por um **Lease** do Kubernetes, e se o node cair outro assume. Ativação: `l2announcements.enabled: true` (exige kube-proxy replacement). Recurso: **CiliumL2AnnouncementPolicy** (quais Services, nodes e interfaces).

**Fluxo completo.** O LB IPAM dá o IP. O BGP ou o L2 fazem a rede chegar a um node. O eBPF faz o DNAT para o pod.

## Cai na prova

- SNAT troca a **origem** (saída). DNAT troca o **destino** (Service → pod).
- Egress Gateway: IP de saída fixo, CiliumEgressGatewayPolicy, `egressIP` existente no node.
- LB IPAM: CiliumLoadBalancerIPPool. Sem anúncio, o IP não é alcançável.
- Mesma rede local → **L2** (ARP). Rede roteada → **BGP**.
- BGP = protocolo, não o roteador. `bgpControlPlane.enabled`.

## Perguntas que eu fiz

**SNAT e DNAT onde acontecem?** O DNAT do Service acontece na saída do pod (eBPF na lxc) ou no `connect()` (socket LB). Tráfego de fora pela NodePort é traduzido na eth0. O SNAT acontece na saída do cluster, na eth0: no node do pod, ou só no node gateway quando há Egress Gateway.

**O Egress Gateway é um Deployment?** Não. É um node comum escolhido por label, e o trabalho é do eBPF.

**Onde fica o IP público?** Você configura numa interface do node gateway. Na AWS: IP privado extra na ENI + Elastic IP.

**Todo o tráfego fica preso num node?** O tráfego que bate na política, sim. Na versão aberta, se o gateway cair, esse tráfego para (HA é Enterprise).

**O pool é um Service novo?** Não. O Service continua do tipo LoadBalancer, e o pool é a CRD com as faixas.

**Preciso marcar o Service para usar o pool?** Só se o pool tiver `serviceSelector`. IP específico: anotação `lbipam.cilium.io/ips`.

**O que é "anunciar o IP"?** O IP não está em nenhuma interface. Mesma rede: o node responde ao ARP (L2). Outra rede: o node ensina a rota ao roteador (BGP).

**O BGP é o roteador?** Não, é a língua. O roteador e os nodes falam BGP numa sessão TCP 179.

## Fontes

- [Egress Gateway](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/Egress-Gateway/page)
- [LoadBalancer IPAM](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/LoadBalancer-IPAM/page)
- [BGP (Border Gateway Protocol)](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/BGPBorder-Gateway-Protocol/page)
- [L2 Announcement](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/BGP-External-Networking/L2-Announcement/page)
