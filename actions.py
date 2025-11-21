import os
import paho.mqtt.publish as publish
MQTT_BROKER = os.getenv('MQTT_BROKER','localhost')
MQTT_PORT = int(os.getenv('MQTT_PORT','1883'))
def execute(action_json):
    a = action_json.get('action')
    if a == 'mqtt_publish':
        topic = action_json['topic']
        payload = action_json['payload']
        publish.single(topic, payload, hostname=MQTT_BROKER, port=MQTT_PORT)
        return {'sent': True, 'topic': topic, 'payload': payload}
    return {'error':'unknown action'}
