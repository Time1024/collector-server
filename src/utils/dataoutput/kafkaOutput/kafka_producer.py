import json

from kafka import KafkaProducer
from kafka.errors import KafkaError


class MyKafkaProducer:
    def __init__(self, addr):
        self.producer = KafkaProducer(bootstrap_servers=[addr],
                                      value_serializer=lambda m: json.dumps(m).encode("utf-8"))

    # Asynchronous by default
    # future = producer.send('my-topic', b'raw_bytes')

    def on_send_success(self, record_metadata):
        print("send kafkaOutput success! topic: " + record_metadata.topic)
        # print(record_metadata.topic)
        # print(record_metadata.partition)
        # print(record_metadata.offset)

    def on_send_error(self, excp):
        print(excp)
        # handle exception

    # produce asynchronously with callbacks

    # block until all async messages are sent
    # producer.flush()

    def sendMsg(self, topic, msg):
        try:
            self.producer.send(topic, msg).add_callback(self.on_send_success).add_errback(self.on_send_error)
        except KafkaError as e:
            print("Failed to send message:", e)
