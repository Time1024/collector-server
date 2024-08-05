import time

from kafka import KafkaProducer
from kafka.errors import KafkaError
import json

# producer = KafkaProducer(bootstrap_servers=['192.168.1.142:9092'], value_serializer=lambda m: json.dumps(m).encode("utf-8"))
producer = KafkaProducer(bootstrap_servers=['localhost:9092'], value_serializer=lambda m: json.dumps(m).encode("utf-8"))

# Asynchronous by default
# future = producer.send('my-topic', b'raw_bytes')

def on_send_success(record_metadata):
    print("send kafka success! topic: " + record_metadata.topic)
    # print(record_metadata.topic)
    # print(record_metadata.partition)
    # print(record_metadata.offset)

def on_send_error(excp):
    print(excp)
    # handle exception

# produce asynchronously with callbacks

# block until all async messages are sent
# producer.flush()

def sendMsg(topic, msg):
    try:
        producer.send(topic, msg).add_callback(on_send_success).add_errback(on_send_error)
    except KafkaError as e:
        print("Failed to send message:", e)


# if __name__ == '__main__':
#     print("start kafka producer")
#     for i in range(10):
#         sendMsg("default2", "kafka producer: " + str(i))
#         time.sleep(3)
#     print("end kafka producer")