# CCA · Domínio 3: eBPF (16%)

> O papel do eBPF no Cilium e por que ele é melhor que módulos de kernel e que o iptables.

## Resumo

**Base.** O kernel faz a mediação entre as aplicações e o hardware. Aplicações rodam em **user space** e pedem serviços ao kernel por **system calls**. O kernel roda em **kernel space** e fala com o hardware pelos drivers.

**O que é eBPF.** Programas pequenos que rodam **dentro do kernel**, sem mudar o código do kernel e sem carregar módulos. O fluxo:
1. você escreve em C restrito (ou Rust, bpftrace);
2. compila para bytecode eBPF;
3. o **verifier** do kernel confere a segurança (o programa termina, acessa memória válida, chama só os *helpers* permitidos);
4. o **JIT** compila para código nativo;
5. o programa é preso a um **hook** e roda a cada evento.

A comunicação com user space é feita pelos **BPF maps**. Programas e mapas podem ser carregados e trocados sem reboot. Carregar exige privilégio (root / `CAP_BPF`), e não há como pular o verifier.

**eBPF vs módulo de kernel.** O módulo (`.ko`, `insmod`/`modprobe`) roda com privilégio total, sem ninguém conferir antes, pode derrubar a máquina e precisa ser recompilado para cada versão de kernel. O eBPF dá um poder parecido, mas com o verifier, sem rebuild e sem reboot.

**Hooks que o Cilium usa.**
- **XDP**: o ponto mais cedo, dentro do driver da placa de rede, antes da pilha de rede. Só na entrada. Bom para DDoS e descarte rápido. O modo nativo exige suporte do driver. O modo genérico funciona com qualquer placa, mas mais tarde. O offload roda na SmartNIC.
- **TC**: depois que o kernel monta o skb, nos dois sentidos. É o hook principal do Cilium (lxc, eth0, cilium_vxlan, cilium_host).
- **Socket (connect)**: com kube-proxy replacement, o Service pode ser traduzido já no `connect()`.

**eBPF vs iptables.** O iptables avalia as regras **em sequência** e reconstrói a lista a cada mudança. O eBPF guarda o estado em mapas hash (muitos por CPU), com busca praticamente constante e atualização barata. Com poucos Services, os dois se parecem. A diferença aparece **em escala**.

**No Cilium.** O eBPF faz o encaminhamento, o load balancing de Services (no lugar do kube-proxy), a NAT, a política e a observabilidade. A **identidade** é uma ideia do Cilium, não do eBPF: o eBPF só oferece hooks e mapas.

**História.** O BPF de 1992 servia para **filtrar/capturar** pacotes (tcpdump), não para bloquear. O eBPF (por volta de 2014, kernel ~3.18) ganhou mapas, verifier e novos hooks. Logo depois (~2015, kernel ~4.1) passou a se prender em kprobes e virou uma ferramenta geral: tracing (bpftrace), segurança (Tetragon, Falco) e profiling (Parca). Hoje o nome nem é tratado como sigla.

## Cai na prova

- Segurança = **verifier**. Desempenho = **JIT**. Ponte com user space = **BPF maps**.
- eBPF não exige reboot nem recompilar o kernel.
- "eBPF executa código arbitrário no kernel" é **falso**: o código é verificado e roda em sandbox.
- XDP = driver da NIC, antes da pilha de rede, só ingress.
- iptables é linear, eBPF é hash. A vantagem aparece em escala.
- eBPF faz L3/L4. L7 vai para o Envoy (e DNS para o proxy de DNS do agent).

## Perguntas que eu fiz

**Posso rodar qualquer programa no kernel?** Não. É lógica pequena e específica: filtrar, contar, redirecionar, registrar. O programa precisa terminar sempre, tem limite de tamanho, só usa *helpers* e não abre arquivos nem faz rede como uma aplicação.

**O verifier é um comando que eu rodo?** Não. É parte do kernel e roda sozinho na hora de carregar o programa. Não testa se o programa funciona: só garante que ele não quebra o kernel.

**O verifier proíbe todo loop?** Não, só o infinito. Loop com limite é permitido.

**O eBPF fala direto com o hardware?** Não. Ele age em hooks do kernel. O mais perto do hardware é o XDP, no driver.

**Se o netfilter já vem carregado, por que eBPF? A comparação com módulo não é balela?** São duas comparações diferentes. **Com módulo**: como colocar lógica nova sua no kernel (identidade, mapa de Services). Sem eBPF, isso exigiria escrever um módulo próprio. **Com iptables**: desempenho, sequencial vs hash. O netfilter é uma "calculadora com botões fixos". O eBPF é programável, com um fiscal conferindo antes.

**Sem XDP, o que acontece?** O pacote é pego no hook TC, um pouco depois e nos dois sentidos. Os hooks de socket (connect) ficam mais acima, perto da aplicação.

**O Envoy roda eBPF?** Não. Ele roda em user space. O Envoy do Cilium só **lê** um mapa (o ipcache) pela syscall `bpf()`, para saber a identidade da origem. Ler um mapa não precisa de hook.

**A cada pod ou Service novo entra um programa novo no kernel?** Service novo ou política nova: só atualização de mapas. Pod novo: programa preso na lxc dele, mais as entradas nos mapas. Na maior parte do tempo, os programas são os mesmos e só os mapas mudam.

**Por que o próprio eBPF não faz L7?** Por causa dos limites do verifier (pilha pequena, loops limitados, tamanho máximo). Montar a conexão TCP, interpretar HTTP de tamanho variável e decifrar TLS é pesado e arriscado demais no kernel. Por isso o Cilium usa o Envoy.

## Fontes

- [eBPF Basics](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/eBPF-Basics/page)
- [Architecture](https://notes.kodekloud.com/docs/Prep-Course-Cilium-Certified-Associate-CCA-Certification/Cilium-Overview/Architecture/page)
