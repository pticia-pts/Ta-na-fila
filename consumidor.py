import json
import os
import time

import pika

RABBITMQ_HOST = "localhost"
RABBITMQ_PORT = 5672
RABBITMQ_USER = "guest"
RABBITMQ_PASSWORD = "guest"
QUEUE_NAME = "fila_manutencao"


def executar_consumidor(nome):
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=60,
        blocked_connection_timeout=30,
    )

    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    # Entrega no máximo uma mensagem não confirmada por vez a este consumidor.
    channel.basic_qos(prefetch_count=1)

    def processar(ch, method, properties, body):
        try:
            mensagem = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            print(f"[{nome}] Mensagem inválida. Descartando.", flush=True)
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        print("\n" + "=" * 55, flush=True)
        print(f"[{nome}] Nova solicitação recebida", flush=True)
        print(f"ID: {mensagem.get('id', 'N/A')}", flush=True)
        print(f"Cliente: {mensagem.get('cliente', 'N/A')}", flush=True)
        print(f"Tipo: {mensagem.get('tipo', 'N/A')}", flush=True)
        print(f"Descrição: {mensagem.get('descricao', 'N/A')}", flush=True)
        print(f"[{nome}] Realizando atendimento...", flush=True)

        # Simula o tempo necessário para executar o serviço.
        time.sleep(20)

        print(f"[{nome}] Solicitação {mensagem.get('id', 'N/A')} concluída.", flush=True)
        # Confirma a mensagem somente depois do processamento.
        ch.basic_ack(delivery_tag=method.delivery_tag)

    print(f"=== TÁ NA FILA | {nome} ===", flush=True)
    print(f"Aguardando mensagens na fila '{QUEUE_NAME}'...", flush=True)

    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=processar,
        auto_ack=False,
    )

    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print(f"\n[{nome}] Interrupção solicitada. Encerrando consumidor...", flush=True)
        if channel.is_open:
            channel.stop_consuming()
    finally:
        if connection.is_open:
            connection.close()
        print(f"[{nome}] Conexão encerrada.", flush=True)


if __name__ == "__main__":
    nome = os.getenv("CONSUMER_NAME", "CONSUMIDOR")
    try:
        executar_consumidor(nome)
    except pika.exceptions.AMQPConnectionError:
        print(
            f"[{nome}] Não foi possível conectar ao RabbitMQ. "
            "Verifique se o broker está em execução."
        )
