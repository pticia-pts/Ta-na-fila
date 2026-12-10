
# 🔧 Tá na Fila

### Sistema de Gerenciamento de Solicitações de Manutenção utilizando RabbitMQ

## 📌 Sobre o Projeto

O **Tá na Fila** é uma aplicação desenvolvida para demonstrar, na prática, o funcionamento do Middleware Orientado a Mensagens (MOM), utilizando o paradigma de **Filas de Mensagens (Message Queue)** por meio do broker RabbitMQ.

O sistema simula o funcionamento de uma empresa que presta serviços de manutenção, permitindo o envio e o gerenciamento de solicitações de atendimento.

Quando um cliente solicita um serviço de manutenção, a solicitação é enviada para uma fila de mensagens no RabbitMQ. Em seguida, dois consumidores executados simultaneamente recebem e processam essas solicitações, simulando o trabalho de técnicos responsáveis pelos atendimentos.

A comunicação ocorre de forma assíncrona, permitindo que o produtor envie solicitações sem precisar aguardar que os consumidores concluam o processamento.

## 🎯 Objetivo

Demonstrar a aplicação dos conceitos de comunicação assíncrona e mensageria em sistemas distribuídos, utilizando um broker de mensagens para realizar a comunicação entre componentes independentes.

O projeto também busca demonstrar a distribuição de tarefas entre consumidores, o desacoplamento dos componentes e o comportamento da fila diante da interrupção de um consumidor.

## ⚙️ Funcionamento do Sistema

A aplicação é composta por três elementos principais:

### 1. Produtor (Producer)

Responsável por receber e enviar as solicitações de manutenção para a fila do RabbitMQ.

Exemplos de solicitações:

- Manutenção de computador;
- Manutenção de notebook;
- Manutenção de impressora;
- Instalação de programas;
- Diagnóstico de problemas técnicos.

### 2. Broker de Mensagens (RabbitMQ)

Responsável por receber, armazenar e distribuir as mensagens enviadas pelo produtor, utilizando uma fila denominada `fila_manutencao`.

### 3. Consumidores (Consumers)

São dois processos executados simultaneamente, responsáveis por receber e processar as solicitações disponíveis na fila.

- **Consumidor 1:** simula o atendimento de solicitações de manutenção.
- **Consumidor 2:** também realiza o processamento das solicitações, trabalhando simultaneamente com o primeiro consumidor.

Cada mensagem é entregue a apenas um consumidor, demonstrando o modelo de comunicação ponto a ponto.

## 🔄 Fluxo de Comunicação

1. O produtor envia uma solicitação de manutenção.
2. O RabbitMQ recebe a mensagem e a armazena na fila.
3. Os consumidores ficam aguardando novas mensagens.
4. O RabbitMQ distribui as solicitações entre os consumidores disponíveis.
5. Um único consumidor processa cada mensagem e confirma seu recebimento por meio do ACK.

## 🧪 Simulação de Interrupção

Para demonstrar o comportamento da fila, será realizada uma simulação na qual um dos consumidores será interrompido durante a execução da aplicação.

Durante essa demonstração:

1. Os dois consumidores serão iniciados.
2. O produtor enviará solicitações de manutenção.
3. Um dos consumidores será interrompido.
4. Novas solicitações serão enviadas pelo produtor.
5. O consumidor que permanecer ativo continuará processando as mensagens.
6. O consumidor interrompido será reiniciado para demonstrar a retomada do processamento.

Com essa simulação, será possível observar como o RabbitMQ auxilia na continuidade da comunicação entre os componentes.

**Observação:** o reconhecimento de mensagens (ACK) e a configuração de filas duráveis serão utilizados para garantir maior confiabilidade no processamento das solicitações.

## 🛠️ Tecnologias Utilizadas

- **Python:** linguagem utilizada no desenvolvimento da aplicação.
- **RabbitMQ:** broker responsável pelo gerenciamento e distribuição das mensagens.
- **Pika:** biblioteca Python utilizada para comunicação com o RabbitMQ.
- **Docker:** ferramenta utilizada para executar o RabbitMQ em um ambiente isolado.
- **Docker Compose:** utilizado para facilitar a configuração e inicialização do broker.

## 📚 Paradigma de Comunicação Escolhido

O paradigma escolhido foi **Message Queue (Fila de Mensagens)**, que utiliza o modelo de comunicação ponto a ponto.

A escolha se justifica porque as solicitações de manutenção representam tarefas individuais que precisam ser processadas por apenas um consumidor.

Esse modelo permite distribuir os atendimentos entre diferentes consumidores, evitando que uma mesma solicitação seja processada simultaneamente por vários técnicos.

## 🔗 Vantagens da Abordagem

- Comunicação assíncrona entre os componentes.
- Desacoplamento entre produtor e consumidores.
- Distribuição de tarefas entre múltiplos consumidores.
- Possibilidade de adicionar novos consumidores.
- Armazenamento temporário de mensagens na fila.
- Maior tolerância a falhas quando utilizadas confirmações de recebimento e configurações adequadas.

## 📂 Estrutura do Projeto

```text
ta-na-fila/
│
├── producer.py
├── consumer1.py
├── consumer2.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🚀 Como Executar

### Pré-requisitos

- Python instalado.
- Docker instalado.
- Docker Compose disponível.

### 1. Clonar o repositório

```bash
git clone https://github.com/pticia-pts/Ta-na-fila.git
```

### 2. Entrar na pasta do projeto

```bash
cd ta-na-fila
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Iniciar o RabbitMQ

```bash
docker compose up -d
```

A interface de gerenciamento do RabbitMQ poderá ser acessada pelo navegador:

```text
http://localhost:15672
```

### 5. Executar os consumidores

Abra dois terminais diferentes.

No primeiro terminal:

```bash
python consumer1.py
```

No segundo terminal:

```bash
python consumer2.py
```

### 6. Executar o produtor

Em outro terminal, execute:

```bash
python producer.py
```

As solicitações serão enviadas para a fila e distribuídas entre os consumidores disponíveis.

## 📊 Resultados Esperados

Ao executar o projeto, espera-se demonstrar:

- Comunicação entre produtor, broker e consumidores.
- Envio e recebimento de solicitações de manutenção.
- Distribuição das mensagens entre dois consumidores.
- Processamento de cada mensagem por apenas um consumidor.
- Execução simultânea dos consumidores.
- Comportamento da fila durante a interrupção de um consumidor.
- Retomada do processamento após a reconexão do consumidor.

## 🎓 Contexto Acadêmico

Projeto desenvolvido em dupla para a atividade prática da disciplina de **Sistemas Distribuídos**, com o objetivo de aplicar os conceitos de Middleware Orientado a Mensagens (MOM), comunicação assíncrona e utilização de brokers de mensagens.

**Integrantes:**

- Bruno Barreto
- Erick Job
- Patricia Pontes

