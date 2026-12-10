# Roteiro de apresentação — Tá na Fila

**Duração:** aproximadamente 10 minutos, incluindo a demonstração.  
**Integrantes:** Bruno Barreto, Erick Job e Patricia Pontes.  
**Abordagem:** fila de mensagens com RabbitMQ.

Todos devem conhecer o funcionamento completo e as respostas ao final, mesmo que cada pessoa conduza uma parte.

## Antes da apresentação

1. Abra o Docker Desktop e aguarde o mecanismo do Docker iniciar.
2. No Git Bash, entre na pasta do projeto. Se o terminal estiver em `~/Documents/MOM`, execute:

   ```bash
   cd Ta-na-fila
   ```

3. Crie o ambiente virtual e instale a dependência, caso ainda não estejam preparados:

   ```bash
   python -m venv .venv
   source .venv/Scripts/activate
   python -m pip install -r requirements.txt
   ```

4. Inicie o broker e confira se o serviço está em execução:

   ```bash
   docker compose up -d
   docker compose ps
   ```

5. Deixe abertos três terminais, todos na pasta `Ta-na-fila` e com o ambiente virtual ativado por `source .venv/Scripts/activate`. Reserve um para cada consumidor e um para o produtor.
6. Abra `http://localhost:15672` e entre com usuário `guest` e senha `guest`. Na aba **Queues and Streams**, a fila `fila_manutencao` aparecerá depois que o produtor ou um consumidor a declarar.
7. Testem os comandos antes da apresentação. Tenham em mente que o processamento simulado leva cinco segundos: para demonstrar uma falha antes do ACK, será preciso interromper o consumidor nesse intervalo.

## 1. Bruno — Contexto e escolha do paradigma (0:00–3:00)

### O que explicar

- **Problema:** uma empresa recebe solicitações de manutenção que precisam ser atendidas por técnicos.
- **Solução:** o produtor envia solicitações para uma fila; dois consumidores representam técnicos que retiram tarefas dessa mesma fila.
- **MOM:** middleware orientado a mensagens é uma camada intermediária que permite a troca de mensagens entre componentes. No projeto, o RabbitMQ é o broker que intermedeia essa comunicação.
- **Escolha:** usamos **fila de mensagens**, pois cada solicitação é uma tarefa para um técnico, não um aviso que precisa ser recebido por todos.
- **Assincronia e desacoplamento:** o produtor envia a solicitação sem esperar o atendimento terminar e não precisa conhecer qual técnico vai processá-la.

### Sugestão de fala

> “Nosso projeto se chama Tá na Fila. Ele simula uma empresa que recebe pedidos de manutenção. Em vez de encaminhar cada pedido diretamente a um técnico, o produtor envia uma mensagem ao RabbitMQ, que a coloca em uma fila. Dois consumidores representam técnicos disponíveis para atender os pedidos. Escolhemos fila de mensagens porque queremos distribuir tarefas, e não mandar o mesmo atendimento para todos os técnicos.”

### Mostre no projeto

- Em `docker-compose.yml`, mostre o serviço RabbitMQ e as portas `5672`, usada pela aplicação, e `15672`, usada pela interface de gerenciamento.
- Na interface do RabbitMQ, mostre que o broker está em execução. A fila pode ser mostrada depois que os consumidores iniciarem.

**Transição:** “Agora o Erick vai mostrar o caminho de uma solicitação e a aplicação funcionando.”

## 2. Erick — Fluxo e demonstração normal (3:00–7:00)

### O que explicar

1. `produto.py` recebe tipo de manutenção, cliente e descrição. Ele cria um ID e uma data e envia os dados em JSON.
2. O RabbitMQ encaminha a mensagem para `fila_manutencao`. Os dois consumidores escutam essa mesma fila.
3. `consumidor1.py` e `consumidor2.py` iniciam a mesma lógica de `consumidor.py`, com nomes diferentes para identificar cada técnico.
4. O técnico simula o atendimento por cinco segundos e envia o **ACK**, confirmação de que terminou o processamento.
5. `prefetch_count=1` limita a uma mensagem não confirmada por consumidor, evitando que um técnico acumule entregas enquanto está ocupado.

### Demonstração

1. No primeiro terminal, execute:

   ```bash
   python consumidor1.py
   ```

2. No segundo terminal, execute:

   ```bash
   python consumidor2.py
   ```

3. Confira que ambos exibem a mensagem de espera. Na interface do RabbitMQ, abra a fila `fila_manutencao` e mostre os dois consumidores conectados.
4. No terceiro terminal, execute:

   ```bash
   python produto.py
   ```

5. Cadastre algumas solicitações, por exemplo, manutenção de notebook para Ana e manutenção de impressora para João. Os campos são preenchidos interativamente.
6. Mostre os IDs exibidos pelo produtor e compare-os com os IDs nos terminais dos técnicos. Aponte qual técnico recebeu cada solicitação e a conclusão após os cinco segundos.
7. Se somente um técnico aparecer nos primeiros envios, cadastre outras solicitações, inclusive enquanto ele estiver ocupado. A distribuição não promete alternância exata.

### Sugestão de fala

> “Aqui os dois técnicos estão conectados à mesma fila. Quando o produtor envia um pedido, o RabbitMQ o entrega a um dos consumidores disponíveis. O ID permite acompanhar o pedido nos logs. Depois de simular o atendimento, o consumidor confirma a mensagem com ACK. Com o limite de uma mensagem não confirmada por técnico, o broker evita entregar outra tarefa àquele consumidor enquanto ele ainda está ocupado.”

**Transição:** “A Patricia vai interromper um técnico e explicar o que acontece com a mensagem.”

## 3. Patricia — Interrupção, limitações e conclusão (7:00–10:00)

### Demonstração de interrupção

1. Mantenha os dois consumidores ativos e envie uma nova solicitação pelo produtor.
2. Observe qual terminal recebeu o pedido e anote o ID. Assim que aparecer **“Realizando atendimento...”**, pressione `Ctrl+C` nesse terminal, antes de terminar o intervalo de cinco segundos.
3. No terminal do outro técnico, procure o **mesmo ID** e aguarde a conclusão. Se ele estiver ocupado, a reentrega pode ocorrer depois que terminar sua tarefa atual.
4. Envie outro pedido e mostre que o consumidor que permaneceu ativo continua trabalhando.
5. Reinicie o consumidor interrompido com `python consumidor1.py` ou `python consumidor2.py`, conforme o técnico que parou. Mostre que ele volta a aguardar tarefas.
6. Se não der tempo de interromper antes da conclusão, explique que o ACK já foi enviado e repita com outro pedido; não apresente essa situação como reentrega.

### O que explicar

- Enquanto uma mensagem está em processamento sem ACK, o broker a considera não confirmada. Se a conexão do consumidor cair antes da confirmação, ela pode voltar à fila e ser entregue novamente.
- A fila foi declarada **durável** e o produtor marca as mensagens como **persistentes**, o que aumenta a confiabilidade em reinicializações, mas não garante ausência de perda em todas as falhas.
- ACK e persistência **não garantem processamento exatamente uma vez**: uma tarefa pode ser executada e depois reentregue se a falha ocorrer antes do ACK. Em um sistema real, o processamento deve ser idempotente para evitar efeitos duplicados.
- Se todos os consumidores estiverem parados, as mensagens aceitas pelo broker permanecem aguardando; se o broker estiver indisponível, o produtor não consegue enviar novas solicitações.

### Sugestão de fala

> “Interrompemos o técnico durante o atendimento, antes da confirmação. O RabbitMQ percebe o encerramento da conexão e pode entregar a mensagem não confirmada ao outro técnico. Isso ajuda na recuperação de falhas, mas não significa que o processamento será sempre exatamente uma vez. Nossa solução é adequada para distribuir tarefas; para notificar vários setores sobre o mesmo evento, usaríamos publicar-assinar.”

## Perguntas obrigatórias — todos devem saber responder

As respostas abaixo são curtas para também servirem de base ao documento da entrega.

### 1. Qual paradigma foi implementado?

**Bruno responde:**

> “Implementamos fila de mensagens, no modelo ponto a ponto, usando RabbitMQ. Um produtor envia solicitações para uma fila compartilhada por dois consumidores.”

### 2. Por que esse paradigma é adequado ao estudo de caso escolhido?

**Bruno responde:**

> “Cada solicitação de manutenção é uma tarefa que deve ser atendida por um técnico. A fila permite distribuir os pedidos entre consumidores disponíveis, sem que o produtor precise escolher um técnico ou esperar o atendimento.”

### 3. Quais seriam as principais mudanças caso fosse utilizada a outra abordagem?

**Erick responde:**

> “Em publicar-assinar, publicaríamos o evento em uma exchange e criaríamos uma fila vinculada para cada assinante. Cada assinante receberia sua própria cópia, por exemplo, para notificar o cliente e atualizar o faturamento. Isso muda o objetivo: em vez de dividir uma tarefa entre técnicos, avisamos vários componentes.”

### 4. Como o broker contribui para o desacoplamento entre os componentes da aplicação?

**Patricia responde:**

> “O produtor envia a mensagem ao broker sem conhecer os consumidores. O RabbitMQ mantém a fila e entrega as solicitações aos técnicos disponíveis, permitindo que produtor e consumidores funcionem e sejam iniciados independentemente.”

## Outras dúvidas prováveis

**O que é ACK?**  
É a confirmação enviada pelo consumidor ao broker. Neste projeto ela é enviada depois do atendimento simulado; sem ACK, uma mensagem pode ser reentregue se o consumidor perder a conexão.

**A mensagem é processada exatamente uma vez?**  
Não há essa garantia. Uma entrega vai para um consumidor por vez, mas uma falha antes do ACK pode causar reentrega e processamento duplicado.

**O que acontece se um técnico parar?**  
O outro pode continuar recebendo tarefas. Uma mensagem do técnico interrompido que ainda não foi confirmada pode ser recolocada na fila e entregue novamente.

**E se os dois técnicos estiverem parados?**  
O RabbitMQ pode manter as mensagens aceitas na fila até um consumidor se conectar. O produtor continua enviando enquanto o broker estiver disponível.

**Qual a diferença entre fila durável e mensagem persistente?**  
A fila durável é configurada para continuar existindo após a reinicialização do broker. A mensagem persistente é marcada para armazenamento persistente; ainda assim, isso não elimina todos os riscos de perda.

**O que significa `prefetch_count=1`?**  
Cada consumidor recebe no máximo uma mensagem não confirmada por vez. Após o ACK, ele pode receber outra.

**E se o RabbitMQ estiver desligado?**  
O produtor e os consumidores não conseguem se conectar. Neste projeto, o produtor não mantém uma fila local para enviar automaticamente depois.

**Dá para adicionar outro técnico?**  
Sim. Pode-se iniciar outra instância da lógica de consumidor conectada à mesma fila; não é necessário alterar o produtor. Todos disputam tarefas da fila, em vez de cada um receber uma cópia.

**O que acontece com uma mensagem que não é JSON válido?**  
O consumidor registra que ela é inválida e envia ACK, descartando-a. O projeto não implementa uma fila de erros.

**Quais são as limitações desta demonstração?**  
O atendimento é simulado, não há banco de dados ou interface de cadastro, e as mensagens podem ser reentregues. A aplicação demonstra mensageria, não um sistema de manutenção completo.

## Encerramento

No terminal do produtor, digite `sair`. Encerre os consumidores com `Ctrl+C`. Se não forem mais usar o broker, executem `docker compose down` na pasta do projeto; o volume de dados é preservado.
