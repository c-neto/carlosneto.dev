# CCA · Domínio 5: Network Observability (8%)

> Hubble (fluxos), Relay, UI e CLI, mais métricas para Prometheus e Grafana.

## Resumo

**Para que serve.** O Hubble usa o eBPF para registrar os fluxos em tempo real: quem fala com quem, os vereditos (encaminhado/descartado e por qual política), DNS e, quando há regra L7, HTTP (método, path, código, latência).

**Arquitetura.**
- **Hubble server**: parte do **processo do agent** (não é container nem subprocesso), em cada node, porta gRPC **4244**. Só vê o próprio node. Os fluxos ficam num buffer circular **em memória** (uns 4 mil por node).
- **Hubble Relay**: Deployment **opcional** que se conecta a todos os servers (via Service `hubble-peer`) e entrega a visão do cluster inteiro. Não guarda nada.
- **Hubble UI**: Deployment com o mapa de serviços. Fala com o Relay.
- **hubble CLI**: na sua máquina, também fala com o Relay. `cilium hubble port-forward` → porta local **4245**. `cilium hubble ui` → porta **12000**.

**Ativação.** `hubble.enabled` (já vem true), `hubble.relay.enabled`, `hubble.ui.enabled`. Aparecem os Services `hubble-peer`, `hubble-relay` e `hubble-ui`. Não exponha o Relay nem a UI na internet.

**Consultas.** `hubble observe` com filtros `--pod`, `--from-pod`, `--to-pod`, `--port`, `--protocol`, `--verdict DROPPED`, `-t policy-verdict` e `-f` (seguir em tempo real). Vereditos: FORWARDED, DROPPED, AUDIT, REDIRECTED, ERROR, TRACED, TRANSLATED.

**Métricas (Prometheus/Grafana).** O Cilium **só exporta**: quem coleta é o seu Prometheus (por exemplo, kube-prometheus-stack). Nada vem ligado por padrão. São três chaves:
- `prometheus.enabled` → agent (porta 9962);
- `operator.prometheus.enabled` → operator (9963);
- `hubble.metrics.enabled` → lista de famílias (dns, drop, tcp, flow, icmp, http), porta 9965. Itens com `:` ou `;` vão entre aspas.

As métricas vão **direto de cada agent** para o Prometheus, sem passar pelo Relay.

**Demo Hubble.** Sem regra L7, você só vê L3/L4 (SYN, SYN-ACK, ACK). Com política, aparecem `policy-verdict ... INGRESS DENIED` + `DROPPED` ou `INGRESS ALLOWED`. Com regra HTTP, aparecem `http-request GET` / `http-response 200`, e o bloqueio L7 é um 403.

## Cai na prova

- Server dentro do agent (4244). Relay agrega (4245 local). UI na 12000.
- UI e CLI dependem do Relay para a visão do cluster.
- Métrica ≠ fluxo. Métrica = número agregado (Prometheus). Fluxo = cada conversa (Hubble).
- HTTP só aparece com regra L7.

## Perguntas que eu fiz

**O Hubble server é um Deployment?** Não, é parte do agent. Deployment é o **Relay**.

**O agent "empurra" os fluxos para o Relay?** Não. O Relay busca nos servers via gRPC, em formato protobuf.

**O Relay guarda em disco?** Não. Ele repassa em tempo real. Os servers guardam só os recentes, em memória. Para histórico, exporte.

**O Relay também exporta as métricas?** Não. As métricas saem de cada agent direto para o Prometheus.

**Então para que serve o Relay se já tenho métricas?** Métrica diz **que** algo está errado (por exemplo, 2% de erro 500). Fluxo diz **o que** deu errado (frontend → backend:80, DROPPED, policy denied). O Relay junta os fluxos de todos os nodes num `hubble observe` e alimenta a UI.

**O eBPF guarda os fluxos?** Não. Ele emite eventos num buffer em anel do kernel. O agent lê, enriquece com pod e identidade, e o Hubble server serve. O Envoy só contribui com os detalhes de L7.

**O Cilium instala Prometheus e Grafana?** Não, só expõe os endpoints.

## Fontes

- [Hubble Basics](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Hubble-Basics/page)
- [Prometheus and Grafana Metrics](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Prometheus-and-Grafana-Metrics/page)
- [Demo Hubble](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Observability/Demo-Hubble/page)
