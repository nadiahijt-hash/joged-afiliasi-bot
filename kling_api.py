import jwt
import time
import requests
import logging

logger = logging.getLogger(__name__)

KLING_BASE_URL = "https://api.klingai.com"

CAMERA_CONTROL_MAP = {
    "general":   None,
    "zoom_in":   {"type": "zoom_in",    "config": {"zoom": 5}},
    "zoom_out":  {"type": "zoom_out",   "config": {"zoom": 5}},
    "pan_left":  {"type": "pan_left",   "config": {"horizontal": -5}},
    "pan_right": {"type": "pan_right",  "config": {"horizontal": 5}},
    "tilt_up":   {"type": "tilt_up",    "config": {"vertical": 5}},
    "tilt_down": {"type": "tilt_down",  "config": {"vertical": -5}},
    "rotate":    {"type": "rotate",     "config": {"clockwise": 5}},
}


def generate_token(access_key: str, secret_key: str) -> str:
    headers = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "iss": access_key,
        "exp": int(time.time()) + 1800,
        "nbf": int(time.time()) - 5,
    }
    return jwt.encode(payload, secret_key, algorithm="HS256", headers=headers)


def create_video_from_image(
    access_key: str,
    secret_key: str,
    image_url: str,
    prompt: str,
    motion_type: str = "general",
    duration: int = 5,
) -> dict:
    token = generate_token(access_key, secret_key)
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "model_name": "kling-v1",
        "image": image_url,
        "prompt": prompt,
        "duration": str(duration),
        "mode": "std",
    }
    cam = CAMERA_CONTROL_MAP.get(motion_type)
    if cam:
        payload["camera_control"] = cam

    logger.info(f"Sending request to Kling AI: motion={motion_type}, duration={duration}")
    resp = requests.post(
        f"{KLING_BASE_URL}/v1/videos/image2video",
        headers=headers,
        json=payload,
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def check_video_status(access_key: str, secret_key: str, task_id: str) -> dict:
    token = generate_token(access_key, secret_key)
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        f"{KLING_BASE_URL}/v1/videos/image2video/{task_id}",
        headers=headers,
        timeout=15,
    )
    resp.raise_for_status()
    return resp.json()
