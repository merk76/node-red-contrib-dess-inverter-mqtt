import json
import asyncio
import sys
import aiohttp
import aiomqtt

# Fix Windows asyncio
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# URL pubblico del tuo inverter
URL = "https://web.dessmonitor.com/public/?sign=42ef245de29dbb8b771230fa75b3d08706ead000&salt=1759760532068&token=CNfb13be68-6741-4680-9fec-4e9c287addf4&action=queryDeviceParsEs&source=1&devcode=2428&pn=Q0047107693840&devaddr=1&sn=55355535553555&i18n=en_US"

# Config MQTT
MQTT_HOST = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "dess/inverter"

async def fetch_data():
    async with aiohttp.ClientSession() as session:
        async with session.get(URL) as resp:
            return await resp.json()

async def publish_mqtt(data):
    async with aiomqtt.Client(MQTT_HOST, MQTT_PORT) as client:
        for param in data["dat"]["parameter"]:
            topic = f"{MQTT_TOPIC}/{param['par']}"
            payload = param["val"]
            await client.publish(topic, payload.encode())
            print(f"Published {payload} to {topic}")

async def main():
    while True:
        try:
            data = await fetch_data()
            await publish_mqtt(data)
        except Exception as e:
            print("Errore:", e)
        await asyncio.sleep(10)

if __name__ == "__main__":
    asyncio.run(main())
