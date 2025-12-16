import aiohttp
import logging
from typing import Optional, Dict, Any, List
import json
import asyncio
from .config import config

logger = logging.getLogger(__name__)

class DjangoAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Общий метод для выполнения запросов к API"""
        if not self.session or self.session.closed:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            )
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        # Добавляем заголовок для аутентификации бота
        headers = kwargs.get('headers', {})
        headers['X-Telegram-Bot-Token'] = config.TELEGRAM_BOT_TOKEN
        kwargs['headers'] = headers
        
        try:
            logger.info(f"Making {method} request to {url}")
            async with self.session.request(method, url, **kwargs) as response:
                response_text = await response.text()
                logger.info(f"Response status: {response.status}")
                
                if response.status in [200, 201]:
                    if response_text:
                        try:
                            return json.loads(response_text)
                        except json.JSONDecodeError as e:
                            logger.error(f"JSON decode error: {e}, response: {response_text[:200]}")
                            return {'text': response_text}
                    return {}
                elif response.status == 204:
                    return {}
                elif response.status == 403:
                    logger.error(f"Authentication failed: {response_text}")
                    return {'error': f'Authentication failed: {response_text}'}
                else:
                    logger.error(f"API Error {response.status}: {response_text[:200]}")
                    return {'error': f'API Error {response.status}: {response_text[:100]}'}
        except aiohttp.ClientError as e:
            logger.error(f"Connection error to {url}: {e}")
            return {'error': f'Connection error: {str(e)}'}
        except asyncio.TimeoutError:
            logger.error(f"Request timeout to {url}")
            return {'error': 'Request timeout'}
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            return {'error': f'Unexpected error: {str(e)}'}
    
    async def get_tasks(self, user_id: int = None, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Получение списка задач"""
        endpoint = 'tasks/'
        params = {}
        if status:
            params['status'] = status
        
        result = await self._make_request('GET', endpoint, params=params)
        
        if isinstance(result, list):
            return result
        elif isinstance(result, dict) and 'results' in result:
            return result['results']
        elif isinstance(result, dict) and 'error' in result:
            logger.error(f"Error getting tasks: {result['error']}")
            return []
        else:
            logger.warning(f"Unexpected response format: {type(result)}")
            return []
    
    async def create_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Создание новой задачи"""
        endpoint = 'tasks/'
        
        # Подготавливаем данные
        prepared_data = {
            'title': task_data.get('title', ''),
            'description': task_data.get('description', ''),
            'priority': task_data.get('priority', 'medium'),
        }
        
        # Добавляем категорию если есть
        if 'category_id' in task_data and task_data['category_id']:
            prepared_data['category_id'] = task_data['category_id']
        
        # Добавляем дату выполнения если есть
        if 'due_date' in task_data and task_data['due_date']:
            prepared_data['due_date'] = task_data['due_date']
        
        headers = {'Content-Type': 'application/json'}
        data = json.dumps(prepared_data)
        
        logger.info(f"Creating task with data: {prepared_data}")
        result = await self._make_request('POST', endpoint, data=data, headers=headers)
        
        return result
    
    async def get_categories(self) -> List[Dict[str, Any]]:
        """Получение списка категорий"""
        endpoint = 'categories/'
        result = await self._make_request('GET', endpoint)
        
        if isinstance(result, list):
            return result
        elif isinstance(result, dict) and 'results' in result:
            return result['results']
        elif isinstance(result, dict) and 'error' in result:
            logger.error(f"Error getting categories: {result['error']}")
            return []
        else:
            logger.warning(f"Unexpected categories response: {type(result)}")
            return []