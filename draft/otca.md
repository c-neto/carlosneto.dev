# Como eu estudo ?

Boa tarde!
 
Eu usei como base o curso preparatório para a certificação OTCA da plataforma KodeKloud (Prep Course – OpenTelemetry Certified Associate (OTCA) Certification).
 
Mas tem um porém: o curso é bastante abrangente. Ele tem 18 horas de duração, muiiito chato slk. Por isso, adotei uma abordagem diferente, que funcionou extremamente bem para mim: usar IA para estudar.
 
A KodeKloud oferece um ambiente chamado Notes KodeKloud, que é gratuito e disponibiliza os cursos em formato de texto.
 
É exatamente o mesmo conteúdo, mas apresentado em texto. O mais interessante é que esse ambiente possui um servidor MCP, que você consegue integrar ao seu aplicativo de IA (eu uso o Claude, mas também funciona bem com o ChatGPT).
 
Assim, no meu celular, pelo aplicativo do Claude, configurei o MCP da KodeKloud e pedi:
 
"Prepare um plano de estudos para o curso de OTCA, baseado no conteúdo do Notes KodeKloud, e ensine o conteúdo de forma resumida e prática, com exemplos e exercícios. Foque somente no que pode cair na prova."
 
Outra coisa importante: eu usei o modo de voz no Claude. É muito melhor do que ficar apenas lendo, porque você consegue conversar com a IA, interrompê-la, perguntar se faz sentido, pedir um resumo da aula com base nas suas dúvidas, fazer exercícios, validar seus conhecimentos explicando algo para que ela o corrija, entre outras possibilidades.

Para mim, essa abordagem funcionou muito melhor do que ler um grande volume de conteúdo.
 
Outra dica é pedir à IA para criar um plano de estudo. Por exemplo: "Quero fazer a prova daqui a 10 dias. Faça um plano de estudo enxuto para a prova e diga quantas aulas eu preciso estudar por dia".
 
Segue os links:
 
- Curso: https://notes.kodekloud.com/docs/Prep-Course-OpenTelemetry-Certified-Associate-OTCA-Certification/index

- KodeKloud MCP Server: https://notes.kodekloud.com/mcp


# Domínio 1 — Fundamentos de Observabilidade (18%)

## Resumo

**O que é o OpenTelemetry**
- Framework **neutro de fornecedor** para gerar, coletar e exportar telemetria. **Não é backend**: não armazena nem exibe nada.
- Peças: **API**, **SDK**, **Collector**, protocolo **OTLP** e **semantic conventions**.
- Ideia central: **instrumentar uma vez, trocar de backend só mudando o exporter** (evita vendor lock-in).

**Sinais**
- **Traces** (caminho de uma requisição, feito de spans), **métricas** (números agregados no tempo), **logs** (registros de eventos). Baggage propaga contexto.
- A **correlação** entre sinais vem do **trace_id** (e span_id) gravado na telemetria.

**Resource**
- Descreve **quem gerou** o dado: `service.name`, host, pod, namespace, nuvem. Vale para todos os sinais da origem.

**Semantic conventions**
- Nomes padronizados de atributos (ex.: `http.response.status_code`). Permitem consultas e dashboards iguais entre fontes.

**Schemas (schema_url)**
- Nomes de atributos **mudam com o tempo** (`http.status_code` → `http.response.status_code`) e quebram dashboards e alertas.
- O **schema** é um **changelog versionado** (YAML). O `schema_url` aponta para ele e fica no resource, tornando o dado ciente de versão.
- URL = nome da família + versão semântica `maior.menor.patch`.
- Regra de leitura: a ferramenta lê a **mesma major** e **minor menor ou igual** ao que suporta. Patch é sempre seguro, minor é compatível, major pode quebrar.
- Seções do arquivo: `all` (roda primeiro, só `rename_attributes`), `resources`, `spans`, `span_events`, `metrics`, `logs`.
- Operações: `rename_attributes`, `rename_events`, `rename_metrics`, `split` (só métricas).
- `apply_to_spans` / `apply_to_metrics` / `apply_to_events` limitam a regra. Sem eles, vale para tudo.
- **Ordem importa**: faça o `split` antes de renomear o atributo que ele usa. Migre **versão por versão**, sem pular.
- Tradução pode ocorrer **no Collector** (schema transform processor com versão alvo) ou na camada de consulta do backend.
- Mantenha as transformações mínimas, focadas em renomear.

**Cardinalidade**
- Número de combinações únicas de atributos numa métrica. Atributos como `user_id` ou `request_id` explodem custo e desempenho.

**Métodos de análise**
- **RED** (para **serviços**): Rate, Errors, Duration. No OTel, o connector `spanmetrics` gera RED a partir de traces.
- **USE** (para **recursos**): Utilization, Saturation, Errors. Vem de `hostmetrics`, `kubeletstats`.
- **SLI** = a medida. **SLO** = a meta interna sobre o SLI. **SLA** = o contrato com penalidade, geralmente mais frouxo que o SLO.

**Backends típicos**
- Jaeger/Tempo: traces. Prometheus: métricas. OpenSearch/Elasticsearch/Loki: logs. Grafana: interface que liga tudo.

## Pegadinhas de prova
- OTel **não** é backend.
- Semantic conventions padronizam **nomes**; schema trata **mudança de nomes entre versões**.
- Mesma major, minor menor ou igual: arquivo 1.1 com ferramenta 1.3 funciona; arquivo 1.3 com ferramenta 1.1 não; major diferente não.
- RED = serviço, USE = recurso.
- SLI mede, SLO é meta, SLA tem penalidade.
- Cardinalidade alta = problema de custo e desempenho.

## Minhas dúvidas (condensadas)

**O Jaeger serve para logs?**
Não. Jaeger guarda e mostra **só traces**. Para logs use OpenSearch, Elasticsearch ou Loki. O Collector manda cada sinal ao destino certo (traces → Jaeger, logs → OpenSearch, métricas → Prometheus) com a mesma configuração.

**Existe uma interface única que correlaciona trace com log?**
Sim. O **Grafana** lê traces (Jaeger/Tempo) e logs (Loki/OpenSearch/Elasticsearch) e liga os dois pelo **trace ID**: do trace você vai para os logs da requisição, e do log vai para o trace. Também há plataformas completas (Datadog, New Relic, Elastic APM).

**Posso salvar o log de qualquer jeito no OpenSearch e consultar por query. Qual o ganho de ter a estrutura do OTel?**
Funciona, o ganho não é obrigatório. É **conveniência quando o ambiente cresce**: os campos têm o mesmo nome em todas as fontes (body, severidade, timestamp, resource), então **uma query serve para tudo**, e o trace ID no mesmo formato permite correlacionar com traces. Com só Nginx e uma aplicação e consultas já resolvidas, o ganho é pequeno.

**Se eu mudar de backend, o que muda?**
Só o **exporter** (no Collector ou no SDK). A instrumentação (counters, histogramas, spans) continua igual.

**Por que existem schemas?**
Porque o dashboard procura o nome antigo, não acha nada e fica vazio mesmo com o dado chegando. O schema registra o que mudou em cada versão, e o Collector pode traduzir.

# Domínio 2 — API e SDK (46%)

## Resumo

### Arquitetura
- **API**: define as **interfaces**. Sem SDK é **no-op** e não exporta nada.
- **SDK**: **implementa** (providers, processors, exporters, samplers, resource).
- **Bibliotecas** usam só a API. Quem configura o SDK é a **aplicação**.
- Hierarquia: **Provider → (Tracer / Meter / Logger) → instrumento ou registro**. São **objetos**, não funções.
- **Exporter** é um objeto do SDK, configurado em código ou por variáveis de ambiente. No Collector, exporter é YAML.

### Traces
- trace_id: **16 bytes (32 hex)**. span_id: **8 bytes (16 hex)**.
- Span context: trace_id, span_id, trace_flags, trace_state.
- Span kind: INTERNAL, SERVER, CLIENT, PRODUCER, CONSUMER.
- Status: **UNSET, OK, ERROR**. Instrumentação não deve marcar OK por conta própria.
- **Event**: algo num instante, com timestamp. **Link**: liga spans de traces diferentes. Atributos descrevem o span.
- Processors: **Simple** (síncrono, debug) e **Batch** (produção).
- Encerramento: `force_flush` **antes** de `shutdown`.

### Contexto e propagação
- Propagação leva o contexto entre serviços: `inject` (sai) e `extract` (entra).
- Padrão: **W3C Trace Context** (`traceparent`, `tracestate`). Baggage usa o header `baggage`.
- **Baggage não vira atributo sozinho**: é preciso copiar para o span.
- Outros: B3. Vários propagators = **CompositePropagator**. Config: `OTEL_PROPAGATORS`.

### Instrumentação
- **Manual**: você escreve os spans. **Library-based**: bibliotecas já instrumentadas (você só ativa). **Zero-code/agente**: sem mexer no código (monkey patching, bytecode, eBPF).
- Java: `-javaagent`. Python: `opentelemetry-instrument` e `opentelemetry-bootstrap`.

### Sampling no SDK
- **Só head sampling**: AlwaysOn, AlwaysOff, TraceIdRatioBased, **ParentBased**.
- `parentbased_traceidratio` respeita a decisão do pai.
- Tail sampling **não** existe no SDK (é do Collector).

### Métricas
- Síncronos: **Counter** (só sobe), **UpDownCounter** (sobe e desce), **Histogram**.
- Assíncronos (callback): **ObservableCounter, ObservableUpDownCounter, ObservableGauge**.
- **View** muda aggregation, atributos ou nome. **MetricReader** coleta. **MetricExporter** envia.
- Temporalidade: **cumulativa** (desde o início) vs **delta** (desde a última coleta).
- Histograma explícito: **N limites geram N+1 buckets**. Buckets no OTLP **não são cumulativos**.
- **Exemplars** ligam uma métrica a um trace.
- **Push** (OTLP) vs **pull** (Prometheus).

### Logs
- OTel **não substitui** sua biblioteca de log: usa **appender/bridge** (ex.: `LoggingHandler` no Python).
- Logs API: `LoggerProvider` → `Logger` (só o **name** é obrigatório) → `emit`. **Todos os campos do emit são opcionais**. `isEnabled` evita trabalho caro quando o nível está desligado. API é thread-safe.
- Logs SDK: LogRecordProcessor (Simple/Batch) e LogRecordExporter. Mudar processor/exporter no provider afeta todos os loggers já criados.
- LogRecord: timestamp, observed_timestamp, severity_text/number, body, attributes, trace_id, span_id, trace_flags, resource, scope.
- Severity: TRACE 1–4, DEBUG 5–8, INFO 9–12, WARN 13–16, ERROR 17–20, FATAL 21–24.
- Log só recebe trace_id/span_id com **tracer configurado e span ativo**. Senão sai **zerado**.

### Variáveis de ambiente
`OTEL_SERVICE_NAME`, `OTEL_RESOURCE_ATTRIBUTES`, `OTEL_EXPORTER_OTLP_ENDPOINT`, `OTEL_EXPORTER_OTLP_PROTOCOL`, `OTEL_TRACES_SAMPLER`, `OTEL_TRACES_SAMPLER_ARG`, `OTEL_PROPAGATORS`.

### Portas OTLP
**4317 = gRPC**, **4318 = HTTP**.

## Pegadinhas de prova
- Sem SDK, nada é exportado.
- Baggage não vira atributo automaticamente.
- Tail sampling **não** é do SDK.
- Log sem span ativo = trace_id **zerado**.
- JSON é **recomendado**, não obrigatório.
- Só `name` é obrigatório no `getLogger`; nenhum campo do `emit` é obrigatório.
- `force_flush` antes de `shutdown`.

## Erros que as aulas contêm (para não cair nelas)
- Exemplo de pipeline de métricas: no Python real, os readers e as views vão no **construtor** do `MeterProvider` (`metric_readers=[...]`, `views=[...]`).
- Uma aula diz que `bucket_counts` são cumulativos. No OTLP são **por bucket**.
- Um segundo exemplo de histograma soma 6 enquanto o `count` é 7.

## Minhas dúvidas (condensadas)

**O que é o TracerProvider?**
É o ponto de configuração do SDK e a fábrica de Tracers: guarda resource, processors, exporters e sampler. A aplicação cria e configura um; as bibliotecas só pedem Tracers.

**Qual a diferença entre zero-code, library-based e manual?**
Manual: você escreve os spans. Library-based: a biblioteca (Flask, requests) já tem instrumentação e você a ativa. Zero-code: um agente instrumenta tudo sem mexer no código. Mais cobertura e menos controle à medida que vai do manual ao zero-code.

**`MeterProvider → Meter → Instrument` é função?**
Não. É uma **hierarquia de objetos**: o provider cria meters (por escopo), e o meter cria instrumentos.

**O exporter é uma parte do código?**
Sim, no SDK: é um objeto (ou configurado por variáveis de ambiente). No Collector, o exporter é uma seção de YAML.

**Tudo precisa vir em JSON para ser log OTel?**
Não. Há 3 camadas: **origem** (qualquer formato; JSON recomendado), **data model** (LogRecord abstrato) e **transporte** (OTLP, normalmente Protobuf).

**Se minha aplicação grava log em arquivo, o arquivo já tem o trace ID?**
Não automaticamente. O SDK anexa trace/span ID no caminho **SDK → Collector**, não na linha gravada em disco. Para o arquivo ter o ID, você coloca o campo no formato do logger (Python: correlação de logs do logging; Java: MDC no Log4j/Logback).

**O Collector consegue descobrir o trace ID de um log em texto cru?**
Não. Ele só extrai o que **já está escrito** na linha. Se o campo não foi gravado, não há de onde tirar.

**A aplicação escreve o log direto para o Collector ou grava em arquivo?**
Dois caminhos válidos. **SDK → Collector (OTLP)**: o SDK anexa o trace ID sozinho, mas se o Collector cair pode haver perda além do buffer. **Arquivo + filelog**: o log fica salvo mesmo se o pipeline cair, mas você precisa gravar o trace ID no formato.

**Se uso OTel, o `/metrics` some?**
Não. Dois caminhos: **pull** (exporter Prometheus no SDK expõe `/metrics` e o Prometheus raspa) ou **push** (OTLP para o Collector, que entrega ao backend).

**Por que o trace_id aparece zerado no log?**
Porque faltou **tracer configurado** ou **span ativo** no momento do log. A demo mostrou o `LoggingHandler` + `TracerProvider` + log dentro de um span resolvendo isso.

# Domínio 3 — Collector (26%)

## Resumo

### O que é e por que existe
- Programa **separado** (binário/container), não uma biblioteca. Configurado em **um arquivo YAML**, sem escrever código.
- **Desacopla** aplicações de backends: trocar backend = trocar exporter, sem redeploy das aplicações.
- Centraliza processamento (sampling, redação, roteamento, enriquecimento) e credenciais.
- Aceita vários formatos de entrada (OTLP, Jaeger, Zipkin, Prometheus, StatsD...).

### Componentes
- **Receiver** (entrada), **Processor** (transforma), **Exporter** (saída), **Connector** (exporter de um pipeline e receiver de outro), **Extension** (fora do pipeline).
- **Declarar não ativa**: só vale o que está em `service` (`pipelines` e `extensions`).
- Um pipeline por **sinal**. Dá para ter vários do mesmo sinal (`traces/prod`, `traces/dev`).
- Nome com barra (`otlp/app`) cria **outra instância** do componente. Receivers precisam de **portas diferentes**.
- **Fan-out**: um pipeline com vários exporters. **Fan-in**: vários receivers em um pipeline.
- Config mínima: um receiver + um exporter ligados em `service.pipelines`.
- Config modular: `${file:...}` inclui arquivo, `${env:VAR:-padrão}` lê variável de ambiente.
- Validar: `otelcol validate --config=...` (ou `otelcol-contrib validate`).

### Distribuições
- **Core**: mínima e estável. **Contrib**: tudo da comunidade (filelog, kafka, prometheus...). **Custom**: feita com o **OCB** (OpenTelemetry Collector Builder) a partir de um manifesto YAML.
- Maturidade: development → alpha → beta → **stable**. Produção: só stable.
- **Feature gates**: ligam recursos experimentais (CLI ou variável de ambiente).
- Imagens `otel/opentelemetry-collector` (core) e `-contrib`.

### Receivers
- `otlp` (4317 gRPC, 4318 HTTP), `prometheus` (raspa), `hostmetrics`, `filelog` (arquivos), `syslog` (514), `journald`, `snmp` (161), `jaeger`, `zipkin` (9411), `opencensus` (55678).
- Kubernetes: `kubeletstats` (por nó, **DaemonSet**), `k8s_cluster` e `k8sobjects` (visão do cluster, **Deployment com 1 réplica**, para não duplicar).

### Processors (rodam na ordem da lista)
- Ordem recomendada: **memory_limiter → enriquecimento/normalização → sampling → batch**.
- `memory_limiter`: protege o **processo inteiro** (`limit_mib`, `spike_limit_mib`); recusa dado novo ao estourar.
- `batch`: libera por **timeout ou tamanho** (o que vier primeiro). Troca latência por eficiência.
- `attributes` (insert/update/delete/hash), `resource`, `resourcedetection`, `k8sattributes`, `filter` (**derruba** o que casa), `transform` (OTTL), `probabilistic_sampler`, `tail_sampling`, `deltatocumulative`, `cumulativetodelta`.
- Três famílias: **alteram** (attributes, k8sattributes), **reduzem** (filter, samplers), **protegem/otimizam** (memory_limiter, batch).

### Exporters e resiliência
- `otlp` (gRPC), `otlphttp` (HTTP; use quando gRPC está bloqueado), `prometheus` (expõe endpoint, pull), `prometheusremotewrite` (empurra, push), `jaeger`, `zipkin`, `kafka`, `file`, `debug`.
- Nome com barra no YAML vai entre aspas.
- Resiliência no próprio exporter: **`sending_queue`** (fila, em memória por padrão; em disco com a extension `file_storage`), **`retry_on_failure`** (backoff exponencial, `max_elapsed_time`), **`timeout`**.
- Fila cheia ou prazo estourado = **descarte** (entrega de melhor esforço).
- **Cada exporter tem sua fila e seu retry**: um destino fora não derruba o outro.
- Segurança: TLS/mTLS, nunca credencial em texto no YAML (env vars, gerenciador de segredos, extension de autenticação como OAuth2). `gzip` reduz banda.
- **Load balancing exporter**: roteia por chave para vários Collectors. Chaves: `traceID` (traces), `service` (padrão de métricas), `resource`, `metric`, `streamID` (últimas duas só métricas), `attributes`. Resolvers: **static, dns, k8s**. Cada destino tem sub-exporter OTLP com fila própria.

### Connectors
- `spanmetrics` (RED + exemplars), `servicegraph`, `routing` (OTTL; `default_pipelines`, `match_once`, `error_mode`), `count`, `sum`, `forward`, `exceptions`.
- Regras sobrepostas **duplicam** dados.

### OTTL
- Linguagem de regras do `transform`, `filter`, `tail_sampling` e `routing`.
- Chaves: `trace_statements`, `metric_statements`, `log_statements`.
- Contexts: traces = `resource`, `span`, `spanevent`; métricas = `metric`, `datapoint`; logs = `log`.
- `set()` altera, `where` condiciona, `conditions` agrupa condição para vários statements.
- `error_mode`: **ignore** (seguro), **silent**, **propagate** (estrito).

### Sampling no Collector
- **Head** (`probabilistic_sampler`): % fixa, decide por hash do trace ID + `hash_seed`. Barato, mas cego a erro e latência.
- **Tail** (`tail_sampling`): espera o **trace completo** (`decision_wait`) e avalia políticas em ordem (status_code, latency, spans_count, string_attribute, rate_limiting...). Custa memória e latência; spans tardios são perdidos.
- Tail exige **todos os spans no mesmo Collector**: camada 1 sem estado com load balancing por `traceID`, camada 2 de tail sampling em **StatefulSet**.
- Combinar: head corta volume base, tail preserva erros e lentos.

### Implantação
- **Agent**: sidecar (por pod) ou DaemonSet (por nó). **Gateway**: Deployment central, sem estado, atrás de um Service.
- Arquitetura em camadas: local (enriquece, batch) → time (filtros) → central (TLS, roteamento, redação, entrega).
- Operator: CRD **`OpenTelemetryCollector`** (`mode`: deployment, daemonset, sidecar, statefulset) e **`Instrumentation`** (auto-instrumentação).
- Injeção: annotation `instrumentation.opentelemetry.io/inject-<linguagem>: "true"` no **template do pod**. Valores: `true`, nome, `namespace/nome`, `false`. Linguagens: Java, .NET, Node.js, Python, Go.
- Pré-requisito do Operator: **cert-manager** (certificados dos webhooks). Instalação: Helm ou manifests.
- `k8sattributes` precisa de **RBAC** (Role/ClusterRole para ler pods, nós, endpoints).
- **TargetAllocator** divide alvos do Prometheus entre Collectors e evita métricas duplicadas.
- Padrão comum: **híbrido** (DaemonSet/sidecar perto da app + gateway central).

### Timeouts e padrões que podem cair (valores de memória, conferir)
- Exemplos das aulas: batch `timeout: 15s` + `send_batch_size: 512`; exporter `timeout: 10s`, `max_elapsed_time: 10m`, `queue_size: 2048`.
- Defaults do Collector (memória): batch `timeout` 200ms e `send_batch_size` 8192; exporter timeout 5s; retry inicial 5s, máximo 30s, `max_elapsed_time` 5m; `tail_sampling` `decision_wait` 30s.
- Defaults do SDK (memória): BatchSpanProcessor delay 5s, export timeout 30s, fila 2048, lote 512; OTLP timeout 10s; leitor de métricas a cada 60s.

## Pegadinhas de prova
- Declarou e não listou em `service` = não roda.
- Extension **não** faz parte do pipeline.
- Filter **derruba** o que casa.
- `memory_limiter` limita o **processo**, não o evento.
- Tail sampling só no Collector e exige todos os spans no mesmo Collector.
- Receivers de cluster (`k8s_cluster`, `k8sobjects`) = 1 réplica; de nó = DaemonSet.
- Para filelog, use a imagem **contrib**.
- `debug` é o nome atual; `logging` é o antigo.
- Latência alta no exporter aponta para backend/rede, não para o Collector.

## Minhas dúvidas (condensadas)

**O Collector é um agente? Preciso escrever código?**
É um **programa separado** (como o Fluent Bit), configurado em YAML, sem código. Pode rodar como **agente** (ao lado da aplicação, por VM, nó ou pod) ou como **gateway** (central).

**O log do Nginx não tem trace ID. Para que ingerir pelo Collector?**
Para **unificar** (mesmo caminho/formato para todas as fontes), **enriquecer** (host, pod, namespace) e **transformar** (parsear campos, redigir dado sensível). Se o Nginx gravar o `traceparent` no log, o Collector extrai e preenche o trace ID. Logs de infra (Nginx etc.) **só entram pelo Collector**, pois ali não há SDK.

**Quem faz o parse do log do Nginx?**
Você, na configuração do receiver `filelog`: se for JSON, uma linha dizendo "parse como JSON" e campos novos viram atributos sozinhos; se for texto, uma regex.

**Poderia usar Fluent Bit direto para o OpenSearch. Qual o ganho do Collector?**
Para só pegar log e mandar ao OpenSearch, o Fluent Bit resolve bem. O ganho do Collector aparece quando você já usa **OTel para traces e métricas**: um ponto único para os 3 sinais, mesma configuração e enriquecimento, e troca de backend só mudando exporter. O Fluent Bit também aceita/emite OTLP, mas o parse para o formato OTel você configura na mão; no Collector o formato nativo já é o do OTel. **Na prova vale o Collector.**

**Como nomeio dois receivers HTTP distintos?**
Com barra e nome: `otlp/app` e `otlp/legado`, em **portas diferentes**. Use os nomes completos nos pipelines. O nome não aparece nos dados: para saber a origem no backend, acrescente um atributo com `attributes`/`resource`.

**Como enriqueço os logs?**
Com **processors** no YAML (`resourcedetection`, `k8sattributes`, `attributes`, `transform`), entre receiver e exporter. Sem código.

**Onde fica `extensions` no YAML?**
Em dois lugares: declarada em `extensions:` (topo) e **ativada** em `service.extensions` (ao lado de `pipelines`, fora dele).

**Por que o sampling vai antes do batch?**
Não é por um mudar o dado do outro: é **desperdício de trabalho**. Se o batch vem primeiro, agrupa itens que o sampling depois descarta. (A dependência de dados vale para `resource`/`attributes` virem **cedo**: o sampling ou filtro seguinte pode decidir por esses atributos.)

**O que acontece se um dos dois destinos está fora?**
Cada exporter tem **fila e retry próprios**: o que falha segura o dado na fila e tenta de novo (backoff) até estourar `max_elapsed_time` ou encher a fila; o outro segue normal. A fila padrão é em memória (perde no reinício); para durabilidade use `file_storage` no `sending_queue.storage`.

**O `memory_limiter` é um processor que "enriquece"?**
Não. Processor é qualquer etapa no meio do caminho; uns mexem no conteúdo, outros no **fluxo**. O `memory_limiter` vigia a memória do processo todo e, ao passar do limite, recusa dado novo (contrapressão) e força GC.

**Por que o modo `deployment` existe? Ele injeta a instrumentação?**
Não injeta nada. O Collector em qualquer modo só **recebe, processa e exporta**. O `deployment` é o **gateway** central (tail sampling, redação, roteamento, saída final). Quem injeta a instrumentação é o **Operator**, por webhook.

**Como funciona a injeção? O Operator é o deployment?**
São **dois deployments diferentes**: o do **Operator** (gerente, tem o webhook) e o do **Collector** (operário, criado pelo Operator a partir da CRD). Ao criar um pod, o Kubernetes chama o webhook do Operator, que **reescreve o manifesto** (init container com o agente + variáveis de ambiente apontando para o Collector). O Operator não roda a aplicação. O cert-manager sustenta o HTTPS do webhook.

**O que é o gateway?**
Collector central, sem estado, várias réplicas atrás de um Service que balanceia. Aplicações, DaemonSets e sidecars mandam para ele, e ele exporta ao backend.

**O `k8sattributes` precisa de um Role?**
Sim: a ServiceAccount do Collector precisa de Role/ClusterRole para ler pods, nós e endpoints. Sem isso, a telemetria sai sem pod/namespace.

**Esse sampling é no Collector? É para proteger o backend?**
Sim, no Collector, e um dos objetivos é proteger o backend de volume e custo, mas **sem perder o que importa** (head corta no cego; tail guarda erros e lentos). O custo é que o Collector precisa estar bem dimensionado (memória, CPU, atraso).

# Domínio 4 — Manutenção e Debug de Pipelines (10%)

## Resumo

### Portas padrão (decorar)
- **8888**: métricas internas do Collector
- **13133**: `health_check`
- **1777**: `pprof`
- **55679**: `zpages`
- Relembrando: OTLP **4317** (gRPC) e **4318** (HTTP)

### Debug exporter
- Imprime a telemetria que passa pelo pipeline nos **logs do Collector**, sem backend.
- `verbosity`: **basic** (resumo de uma linha), **normal** (+ resource e escopo), **detailed** (tudo).
- Precisa estar **declarado e listado no pipeline** de cada sinal.
- `sampling_initial` / `sampling_thereafter` limitam o volume.
- Só para testes: `detailed` pode vazar dado sensível e gera muito volume.
- Nome atual: `debug`. Antigo: `logging`.

### Logs internos do Collector
- Padrão: **INFO no stderr**. Config em `service.telemetry.logs`.
- `level`: DEBUG, INFO, WARN, ERROR (produção: WARN/ERROR). `encoding: json`, `sampling`, `output_paths`, `error_output_paths`.
- **`level` (log do Collector) é independente da `verbosity` (dado impresso)**. Para a saída do debug aparecer, o nível precisa ser pelo menos INFO.
- Ler: `journalctl -u otelcol-contrib -f`, `docker logs -f`, `kubectl logs -f`.
- Primeiro lugar para olhar quando o pipeline não sobe ou nada chega ao backend (procure "Everything is ready").

### Métricas internas
- Configuradas em **`service.telemetry.metrics.readers`** (reader pull com exporter prometheus na 8888, ou push periódico por OTLP). **Não é extension.**
- Nome: `otelcol_<componente>_<ação>_<sinal>_<sufixo>`.
- `otelcol_receiver_accepted_spans_total` / `otelcol_receiver_refused_spans_total`
- **`otelcol_processor_refused_spans_total`**: recusa por pressão de memória (`memory_limiter`)
- `otelcol_exporter_sent_spans_total` / **`otelcol_exporter_send_failed_spans_total`**
- Fila crescendo = **backpressure**. `exporter_enqueue_failed_*` = fila cheia.
- Roteiro: receivers (entrada) → falhas no exporter (conexão/backend) → fila e processors (backpressure) → CPU/memória.

### Extensions de diagnóstico
- Todas declaradas em `extensions:` **e** ativadas em `service.extensions`.
- **health_check (13133)**: GET na raiz devolve 200 OK + JSON (`status`, `upSince`, `uptime`). Usado em **liveness** (reinicia o container) e **readiness** (tira do balanceamento enquanto sobe). Em Docker, publique a porta.
- **zpages (55679)**: páginas ao vivo em `/debug/`: `servicez` (build/runtime), `pipelinez` (pipelines efetivos), `extensionz`, `featurez` (feature gates), `tracez` (spans internos por latência). Não é endpoint de métricas.
- **pprof (1777)**: profiler do Go (CPU, heap/allocs, goroutine, mutex, block). Perfil de CPU: `/debug/pprof/profile?seconds=N`; análise com `go tool pprof`; no flame graph, blocos **largos** = pontos quentes. Uso avançado, não rotina.
- Nunca exponha pprof, zPages ou métricas em redes não confiáveis.

### Quando usar o quê
- **Métricas**: visibilidade operacional (chegou? foi entregue? uso de recursos).
- **Health check**: batida de coração para orquestrador.
- **zPages**: depuração interativa ao vivo.
- **pprof**: gargalo de CPU/memória sob carga real.
- No dia a dia: métricas + health + zPages. pprof só em investigação.

### Escalar o Collector
- **Stateless**: réplicas idênticas atrás de um load balancer.
- **Scrapers do Prometheus**: duplicam métricas se vários raspam o mesmo alvo → **sharding com target allocator** (`http_sd_config`).
- **Stateful (tail sampling)**: roteamento consistente por hash do **trace ID** (load balancing exporter), em StatefulSet.
- Sintoma → ação:
  - spans recusados por processor → mais CPU/memória, mais réplicas, ajustar `memory_limiter`
  - fila do exporter crescendo (uso sustentado em torno de 70%) → mais fila, ajustar timeout/retry, mais réplicas
  - latência alta no exporter → problema de **backend/rede**; **escalar o Collector só amplifica a falha**
- Identifique **qual sinal** está sobrecarregado e escale só aquele pipeline.

### Problemas comuns de configuração
- Componente declarado e não listado em `service` (inativo).
- Ordem errada de processors.
- Endereço antigo de métricas (`metrics.address`); o atual é `telemetry.metrics.readers`.
- Exporter `debug` esquecido em produção.
- Conflito de portas. Erro de YAML (indentação): valide com `otelcol validate`.

## Pegadinhas de prova
- Recusa de spans por memória → `otelcol_processor_refused_spans_total`.
- Falha de envio → `otelcol_exporter_send_failed_spans_total`.
- Métricas internas **não** são extension; health, zpages e pprof **são**.
- `level` ≠ `verbosity`.
- Latência alta no exporter: não escale o Collector, olhe o backend.
- pprof = Go profiler (CPU/memória); zPages = estado interno ao vivo.

## Minhas dúvidas (condensadas)

**Qual a diferença entre o debug exporter e os logs internos?**
O debug exporter mostra os **dados de telemetria** que passam (spans, métricas, logs). Os logs internos mostram **o que o Collector está fazendo** (subiu? carregou o pipeline? erros). Cada um tem seu controle (`verbosity` vs `telemetry.logs.level`).

**Quando eu uso cada ferramenta de diagnóstico?**
Métricas para saber *onde* está o problema; logs internos para o *porquê* de subir/falhar; zPages para ver o estado ao vivo; health para o orquestrador; pprof só para gargalo de desempenho.

**Scaling: quando escalar o Collector não resolve?**
Quando a latência alta está no exporter: o gargalo é backend ou rede. Escalar o Collector só gera mais pressão e mais falha; resolva ou escale o backend primeiro.
