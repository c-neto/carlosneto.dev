# CCA · Domínio 6: Installation & Configuration (8%)

> O que a instalação cria, CLI vs Helm, cilium vs cilium-dbg, e como ver e mudar a configuração.

## Resumo

**O que é criado (no kube-system).**
- DaemonSet `cilium` (agent) e DaemonSet `cilium-envoy` (L7), um pod por node.
- Deployment `cilium-operator` (réplicas para HA).
- ConfigMaps `cilium-config` (opções do agent) e `cilium-envoy-config` (bootstrap do Envoy).
- Uma ServiceAccount por componente + ClusterRoles/ClusterRoleBindings.
- CRDs: CiliumNetworkPolicy, CiliumClusterwideNetworkPolicy, CiliumEndpoint, CiliumNode, CiliumIdentity etc.

**Instalação pela CLI.** `cilium install` usa o **contexto atual do kubeconfig** (confira antes). `cilium status --wait` espera tudo ficar OK. `cilium install --dry-run` mostra o YAML sem aplicar. `cilium uninstall` remove. Para customizar: `--helm-set chave=valor` ou `--values values.yaml`. A CLI usa os **templates do Helm por dentro**, sem precisar do Helm instalado.

**Instalação pelo Helm.** `helm repo add cilium https://helm.cilium.io` → `helm show values cilium/cilium > values.yaml` → `helm install cilium cilium/cilium -n kube-system -f values.yaml`. Para conferir: `helm get manifest cilium -n kube-system`. Combina com GitOps.

**Duas ferramentas chamadas `cilium`.**
- **CLI local**: instala, mostra o status geral e roda `cilium connectivity test`.
- **Dentro do pod do agent**: `cilium-dbg` (antigo `cilium`), um cliente da API local do agent, para debug fino daquele node: `cilium-dbg status`, `endpoint list`, `identity list`, `service list`, `bpf lb list`. Quem sobe o agent é o binário `cilium-agent`.

**Configuração.** `cilium config view` mostra o `cilium-config`. `cilium config set debug true` altera o ConfigMap **e reinicia os pods** (o agent só lê a configuração ao subir). Não deixe o debug ligado em produção.

## Cai na prova

- Agent e Envoy = DaemonSet. Operator = Deployment. Namespace = kube-system.
- ConfigMap principal: `cilium-config`.
- CLI = contexto atual do kubeconfig. `--wait` fica no `status`. `--dry-run` mostra sem aplicar.
- CLI e Helm usam o mesmo chart. Repo `helm.cilium.io`, chart `cilium/cilium`, `helm show values`.
- `cilium config set` reinicia os agents.
- Debug de node = `cilium-dbg` dentro do pod do agent.

## Perguntas que eu fiz

**Helm e `cilium install` são coisas diferentes?** São comandos diferentes, mas o `cilium install` gera os manifestos com o chart do Helm, e por isso as flags se chamam `--helm-set`.

**Como passo uma opção pela CLI (por exemplo, roteamento nativo)?** `--helm-set routingMode=native` ou `--values values.yaml`.

**Para que serve o `cilium-dbg` se tenho a CLI?** A CLI vê o cluster de fora. O `cilium-dbg` vê um node por dentro (mapas, identidades, IPs, política, KubeProxyReplacement).

**O `cilium-dbg` sobe o agent?** Não, é só um cliente. Se ele não conecta, o agent daquele node está fora.

**Se o kube-proxy foi substituído, o `cilium-dbg` deixa de conectar?** Não. Ele sempre conecta. Você olha a linha `KubeProxyReplacement` no `cilium-dbg status`.

## Fontes

- [Installation Overview](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-Overview/page)
- [Installation with CLI](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-with-CLI/page)
- [Installation with Helm](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Installation-with-Helm/page)
- [Note About Cilium CLI](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Installing-Configuring-Cilium/Note-About-Cilium-CLI/page)
- [Cilium CLI](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Exploring-Cilium/Cilium-CLI/page)
