import logging
import requests
import uuid

class GigaChatAPI:
    def __init__(self, client_secret):
        self.client_secret = client_secret
        self.access_token = None
    
    def get_access_token(self):
        """Получение токена доступа"""
        try:
            url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
            headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json',
                'RqUID': str(uuid.uuid4()),
                'Authorization': f'Basic {self.client_secret}'
            }
            data = {
                'scope': 'GIGACHAT_API_PERS'
            }
            
            logging.info("Запрос нового токена GigaChat...")
            response = requests.post(url, headers=headers, data=data, verify=False, timeout=10)
            response.raise_for_status()
            
            self.access_token = response.json()['access_token']
            logging.info("Токен GigaChat успешно получен")
            return True
        except Exception as e:
            logging.error(f"Ошибка получения токена GigaChat: {e}")
            return False
    
    def send_message(self, messages):
        """Отправка сообщения в GigaChat"""
        try:
            if not self.access_token and not self.get_access_token():
                return None
            
            url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Authorization': f'Bearer {self.access_token}'
            }
            
            formatted_messages = []
            for msg in messages[-10:]:
                formatted_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            payload = {
                "model": "GigaChat",
                "messages": formatted_messages,
                "temperature": 0.7,
                "max_tokens": 1000
            }
            
            logging.info(f"Отправка запроса к GigaChat API, сообщений: {len(formatted_messages)}")
            response = requests.post(url, headers=headers, json=payload, verify=False, timeout=30)
            
            if response.status_code == 401:
                logging.warning("Токен устарел, запрашиваем новый...")
                self.get_access_token()
                headers['Authorization'] = f'Bearer {self.access_token}'
                response = requests.post(url, headers=headers, json=payload, verify=False, timeout=30)
            
            response.raise_for_status()
            result = response.json()
            logging.info("Успешный ответ от GigaChat API")
            
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.Timeout:
            logging.error("Таймаут запроса к GigaChat API")
            return None
        except requests.exceptions.ConnectionError:
            logging.error("Ошибка соединения с GigaChat API")
            return None
        except Exception as e:
            logging.error(f"Ошибка GigaChat API: {e}")
            return None

async def call_gigachat_api(gigachat, messages):
    """Функция для запроса к GigaChat API"""
    try:
        reply = gigachat.send_message(messages)
        if reply:
            return reply
        else:
            logging.warning("GigaChat API вернул пустой ответ")
            return "В настоящее время сервис временно недоступен. Попробуйте позже." 
    except Exception as e:
        logging.error(f"Критическая ошибка вызова GigaChat: {e}")
        return "В настоящее время сервис временно недоступен. Попробуйте позже."