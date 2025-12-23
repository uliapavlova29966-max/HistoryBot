# GigaChat Integration Function Reference

## Primary Function: get_gigachat_response()

```python
async def get_gigachat_response(prompt: str, history: list = None) -> Optional[str]:
    """
    Send request to GigaChat API and return the response.
    
    Args:
        prompt (str): User's request/question
        history (list, optional): Previous conversation messages for context
    
    Returns:
        Optional[str]: Response from GigaChat or None if error
    
    Raises:
        Logs errors instead of raising exceptions
    """
```

### Implementation Details

**API Endpoint**: `https://gigachat.devices.sberbank.ru/api/v1/chat/completions`

**HTTP Method**: POST

**Headers Required**:
- `Content-Type: application/json`
- `Accept: application/json`
- `Authorization: Bearer {GIGACHAT_API_KEY}`

**Request Payload Structure**:
```json
{
    "model": "GigaChat-2",
    "messages": [
        {"role": "system", "content": "System prompt here"},
        {"role": "user", "content": "User question"}
    ],
    "temperature": 0.7,
    "top_p": 0.95,
    "max_tokens": 2000,
    "stream": false
}
```

**Response Structure**:
```json
{
    "choices": [
        {
            "message": {
                "content": "GigaChat response text here",
                "role": "assistant"
            },
            "finish_reason": "stop",
            "index": 0
        }
    ],
    "created": 1706096547,
    "model": "GigaChat-2",
    "usage": {
        "prompt_tokens": 173,
        "completion_tokens": 12,
        "total_tokens": 185
    }
}
```

## Alternative Function Name Alias

If you need a function specifically named `generate_post_gigachat()`, add this alias:

```python
async def generate_post_gigachat(prompt: str, history: list = None) -> Optional[str]:
    """
    Alias for get_gigachat_response() for compatibility.
    Generates content using GigaChat API.
    
    Args:
        prompt (str): User prompt/request
        history (list, optional): Conversation history
    
    Returns:
        Optional[str]: Generated response
    """
    return await get_gigachat_response(prompt, history)
```

## Usage Examples

### Simple Request
```python
response = await get_gigachat_response(
    "Tell me about the French Revolution"
)
print(response)
```

### With Conversation History
```python
history = [
    {"role": "user", "content": "What caused WWII?"},
    {"role": "assistant", "content": "World War II had several causes..."}
]

response = await get_gigachat_response(
    "Tell me more about the economic factors",
    history=history
)
```

## Error Handling

The function handles these scenarios:
- Missing API keys: Returns None, logs error
- API connection errors: Logs exception, returns None
- Unexpected API response format: Logs error, returns None
- HTTP status codes != 200: Logs error response, returns None

## Configuration Variables (.env)

Required environment variables:
```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
GIGACHAT_API_KEY=your_gigachat_api_key
GIGACHAT_AUTH_SCOPE=GIGACHAT_API_PERS
GIGACHAT_API_URL=https://gigachat.devices.sberbank.ru/api/v1
```

## Model Options

Available GigaChat models:
- `GigaChat-2` - Latest version (default)
- `GigaChat-2-Pro` - Professional version
- `GigaChat-2-Max` - Maximum capabilities
- `GigaChat-2-preview` - Preview features

## Performance Parameters

- **temperature**: 0.7 (controls creativity, 0=deterministic, 1=creative)
- **top_p**: 0.95 (nucleus sampling)
- **max_tokens**: 2000 (response length limit)
- **stream**: false (return complete response)

