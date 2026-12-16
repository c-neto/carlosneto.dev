# CCA · Domínio 7: Cluster Mesh (8%)

> Conectar vários clusters, Services globais e políticas entre clusters.

## Resumo

**Para que serve.** Junta vários clusters numa rede só: pod fala com pod entre clusters, há load balancing e failover entre clusters (global services) e políticas que reconhecem o cluster de origem.

**Pré-requisitos.**
1. Mesmo routing mode em todos (todos túnel ou todos nativo).
2. Pod CIDRs **sem sobreposição**.
3. Nodes de um cluster alcançam os nodes dos outros.
4. `cluster.name` e `cluster.id` únicos em cada cluster.

**Como ligar.** `cilium clustermesh enable` **em cada cluster** (por exemplo, `--service-type LoadBalancer`). Isso cria o Deployment e o Service `clustermesh-apiserver` (kube-system, porta **2379**). Por dentro há um etcd **próprio do mesh** (não é o do Kubernetes), um apiserver que copia Services, identidades e nodes do cluster para esse etcd, e o KVStoreMesh. Depois, `cilium clustermesh connect` **uma vez por par** (vale para os dois sentidos). Para conferir: `cilium clustermesh status`.

**Malha completa.** A conexão não "passa adiante": todo par precisa do seu connect. Número de connects = n × (n − 1) / 2 (3 clusters → 3; 4 → 6; 5 → 10).

**KVStoreMesh** (padrão). Copia os dados dos clusters remotos para o etcd local, e os agents leem só o local. Menos conexões e menos carga. Para desligar: `--kvstore-mesh=false`. Os dados do próprio cluster o agent continua lendo do API server.

**Global Service.** Por padrão, o Service usa só os pods locais. Crie o Service **idêntico** (nome, namespace, portas) em cada cluster, com estas anotações:
- `service.cilium.io/global: "true"` → liga o balanceamento entre clusters e o failover (obrigatória);
- `service.cilium.io/shared: "false"` → este cluster **não divulga** os próprios pods, mas continua usando os remotos (o padrão é true);
- `service.cilium.io/affinity: local | remote | none` → preferência (none é o padrão). Local = fica no cluster e só sai em falha. Remote = prefere os outros clusters (útil em manutenção).

Os backends remotos aparecem só nos mapas do eBPF (`cilium-dbg service list`), não no EndpointSlice.

**Cluster Mesh Network Policy.** A política vale só no cluster onde é aplicada: para ter a mesma regra em todos, aplique o arquivo em cada um. Para filtrar pela origem, use o label `io.cilium.k8s.policy.cluster: <cluster.name>`. O agent coloca esse label na **identidade**, sem webhook, e ele não aparece no `kubectl get pod --show-labels`.

## Cai na prova

- Quatro pré-requisitos: routing igual, CIDRs sem sobreposição, nodes alcançáveis, nome/ID únicos.
- `clustermesh enable` em cada cluster. `connect` uma vez por par.
- `clustermesh-apiserver` = Deployment, porta 2379, etcd próprio. KVStoreMesh ligado por padrão.
- Anotações: `global` (liga), `shared` (divulga ou não), `affinity` (local/remote/none).
- `shared: false` controla quem enxerga **os seus** pods, não quais pods você enxerga.
- Política entre clusters: `io.cilium.k8s.policy.cluster`.

## Perguntas que eu fiz

**Todo cluster tem o seu clustermesh-apiserver?** Sim, com o próprio etcd, para publicar os dados dele.

**Precisa ser LoadBalancer?** Não. Pode ser NodePort, desde que os outros clusters alcancem o endereço.

**Configuro à mão os endereços dos outros clusters?** Não. O `connect` faz isso (Secret `cilium-clustermesh`). Pelo Helm: `clustermesh.config.clusters`.

**Tem ordem certa do A para o B?** Não. Um connect vale para os dois sentidos.

**Se o 1 fala com o 3 e o 1 fala com o 2, o 2 enxerga o 3?** Não. Cada cluster busca direto em cada remoto: o 2 precisa do próprio connect com o 3.

**É fatorial?** Não, é número de pares: n × (n − 1) / 2.

**O clustermesh é um DaemonSet?** Não, é Deployment. O único DaemonSet é o agent, que já existia.

**O agent lê o etcd do mesh e escreve no eBPF?** Sim, só os dados remotos: o ipcache com IP e identidade remotos, e os mapas de Service com os backends remotos.

**O Global Service é um Service normal?** Sim. Só a anotação é do Cilium.

**Com `shared: false` no B, ele só acessa os próprios pods?** Não, é o contrário. O B continua acessando os pods do A, mas o A deixa de ver os pods do B.

**Existe anotação de failover?** Não. O failover vem com o `global`. A `affinity` só escolhe a preferência.

**O label do cluster é colocado por webhook?** Não. O agent coloca na identidade, e a política casa com os labels da identidade, não do objeto Pod.

## Fontes

- [Cluster Mesh Basics](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Cluster-Mesh-Basics/page)
- [Global Service](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Global-Service/page)
- [Cluster Mesh Network Policy](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cluster-Mesh/Cluster-Mesh-Network-Policy/page)
