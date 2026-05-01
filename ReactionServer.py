import asyncio
import random
import time
from gpiozero import LED, Button
from RPLCD.i2c import CharLCD
import websockets

LED_PIN = 17
BUTTON_PIN = 27

led = LED(LED_PIN)
button = Button(BUTTON_PIN, pull_up=True)

# Ret 0x27 til 0x3f hvis dit display bruger 0x3f
lcd = CharLCD('PCF8574', 0x27, cols=16, rows=2)


async def reaction_game(websocket):
    await websocket.send("Connected to Raspberry Pi")

    lcd.clear()
    lcd.write_string("Connected")
    lcd.cursor_pos = (1, 0)
    lcd.write_string("to PC")

    while True:
        await websocket.send("Get ready...")
        led.off()

        lcd.clear()
        lcd.write_string("Get ready...")

        await asyncio.sleep(random.uniform(2, 6))

        led.on()
        start_time = time.perf_counter()

        await websocket.send("LED ON! Press button!")

        lcd.clear()
        lcd.write_string("PRESS BUTTON!")

        # Vent på knap uden at blokere async-loopet
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, button.wait_for_press)

        reaction_time = time.perf_counter() - start_time
        led.off()

        message = f"Reaction time: {reaction_time:.3f} seconds"
        await websocket.send(message)

        lcd.clear()
        lcd.write_string("Reaction time:")
        lcd.cursor_pos = (1, 0)
        lcd.write_string(f"{reaction_time:.3f} sec")

        await asyncio.sleep(2)


async def main():
    try:
        lcd.clear()
        lcd.write_string("Waiting for")
        lcd.cursor_pos = (1, 0)
        lcd.write_string("PC client...")

        async with websockets.serve(reaction_game, "0.0.0.0", 5000):
            print("WebSocket server running on port 5000")
            await asyncio.Future()

    finally:
        led.off()
        lcd.clear()


asyncio.run(main())
