import os
import paho.mqtt.client as mqtt
MQTT_BROKER = os.getenv('MQTT_BROKER','localhost')
TOPIC = 'home/living/plug1/set'
def publish(payload='ON'):
    client = mqtt.Client()
    client.connect(MQTT_BROKER, 1883, 60)
    client.publish(TOPIC, payload)
    client.disconnect()
if __name__ == '__main__':
    publish('ON')
    print('Published ON to', TOPIC)
