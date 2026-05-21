import requests
import json
from typing import Dict, Any, Optional
from config import Config


class LLMClient:
    def __init__(self):
        self.base_url = Config.LLM_API_BASE_URL
        self.model = Config.LLM_MODEL
        self.api_key = Config.LLM_API_KEY
        self.timeout = Config.LLM_TIMEOUT

    def generate(self, prompt: str) -> Optional[str]:
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.1,
                "top_p": 0.9
            }

            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=self.timeout
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                raise Exception(f"LLM API 调用失败: {response.status_code} - {response.text}")
        except requests.Timeout:
            raise Exception("LLM API 调用超时")
        except requests.ConnectionError:
            raise Exception("无法连接到 LLM API 服务，请确认服务是否启动")
        except Exception as e:
            raise Exception(f"LLM 调用出错: {str(e)}")

    def generate_with_format(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        full_prompt = system_prompt + "\n\n" + prompt if system_prompt else prompt
        return self.generate(full_prompt)
