import json
import uuid
from datetime import datetime, timezone

import pika

RABBITMQ_HOST = "localhost"
RABBITMQ_PORT = 5672
RABBITMQ_USER = "guest"
RABBITMQ_PASSWORD = "guest"
QUEUE_NAME = "fila_manutencao"


def conectar():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASSWORD)
    parameters = pika.ConnectionParameters(
        host=RABBITMQ_HOST,
        port=RABBITMQ_PORT,
        credentials=credentials,
        heartbeat=60,
        blocked_connection_timeout=30,
    )
    return pika.BlockingConnection(parameters)


def main():
    connection = conectar()
    channel = connection.channel()

    # Fila durável: continua existindo após reinicialização do broker.
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    print("=== TÁ NA FILA | PRODUTOR ===")
    print("Digite os dados da solicitação. Para encerrar, digite 'sair' no tipo.")

    try:
        while True:
            tipo = input("\nTipo de manutenção (ou 'sair'): ").strip()
            if tipo.lower() == "sair":
                break
            if not tipo:
                print("Informe o tipo de manutenção.")
                continue

            cliente = input("Nome do cliente: ").strip() or "Cliente não informado"
            descricao = input("Descrição do problema: ").strip() or "Sem descrição"

            mensagem = {
                "id": str(uuid.uuid4())[:8],
                "tipo": tipo,
                "cliente": cliente,
                "descricao": descricao,
                "criada_em": datetime.now(timezone.utc).isoformat(),
            }

            channel.basic_publish(
                exchange="",
                routing_key=QUEUE_NAME,
                body=json.dumps(mensagem, ensure_ascii=False).encode("utf-8"),
                properties=pika.BasicProperties(
                    delivery_mode=pika.DeliveryMode.Persistent,
                    content_type="application/json",
                ),
            )

            print(
                f"[PRODUTOR] Solicitação {mensagem['id']} enviada "
                f"para a fila '{QUEUE_NAME}'."
            )
    except KeyboardInterrupt:
        print("\n[PRODUTOR] Encerrando...")
    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    try:
        main()
    except pika.exceptions.AMQPConnectionError:
        print(
            "[ERRO] Não foi possível conectar ao RabbitMQ. "
            "Verifique se o Docker Compose está em execução."
        )
