import math
import threading
import urllib.parse

import adamo

robot = adamo.Robot(name="widget-gallery")
robot.set_layout("widget-gallery.json")
robot.attach_video("main", pipeline="videotestsrc is-live=true pattern=ball")
state = robot.state_store()
controls = {"lights": True, "assist": False, "gear": "D", "mode": "teleop", "limit": 6, "record": True, "task": "Load the pallet", "cameras": ["front"]}
control_keys = {"set_lights": "lights", "set_assist": "assist", "set_gear": "gear", "set_mode": "mode"}


@robot.on("json/widget/controls")
def on_controls(sample):
    action = sample.message["action"]
    controls[control_keys[action["name"]]] = next(iter(action["context"].values()))
    state.set("controls", controls)


def wave(tick, phase):
    return [3 + 2 * math.sin((tick + index) / 5 + phase) + 0.4 * math.sin((tick + index) * 1.7 + phase) for index in range(40)]


def stream_drive():
    for tick, _ in enumerate(adamo.Rate(2)):
        speed = 6 + 4 * math.sin(tick / 4)
        heading_svg = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='-50 -50 100 100' width='100' height='100'><circle r='44' fill='none' stroke='#475569' stroke-width='4'/><path d='M0 -34 L13 22 L0 12 L-13 22 Z' fill='#38bdf8' transform='rotate({tick * 15})'/></svg>"
        state.set("drive", {"heading_image": "data:image/svg+xml;utf8," + urllib.parse.quote(heading_svg), "speed_kmh": speed, "speed_text": f"{speed:.1f}", "battery_text": "76", "gear": controls["gear"], "left_current": wave(tick, 0), "right_current": wave(tick, 2)})


state.set("controls", controls)
threading.Thread(target=stream_drive, daemon=True).start()
robot.run()
