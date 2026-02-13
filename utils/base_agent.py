"""
Base Agent class for all refactoring agents
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()


class BaseAgent(ABC):
    """Base class for all refactoring agents"""
    
    def __init__(self, name: str, description: str, config: Dict[str, Any]):
        self.name = name
        self.description = description
        self.config = config
        self.llm_provider = os.getenv("LLM_PROVIDER", "openai")
        self.llm_model = config.get("llm_model", "gpt-3.5-turbo")
        self.max_tokens = config.get("max_tokens", 2000)
        self.temperature = config.get("temperature", 0.3)
        
    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's main task"""
        pass
    
    async def call_llm(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call LLM with the given prompt"""
        if self.llm_provider == "openai":
            return await self._call_openai(prompt, system_prompt)
        elif self.llm_provider == "anthropic":
            return await self._call_anthropic(prompt, system_prompt)
        elif self.llm_provider == "groq":
            return await self._call_groq(prompt, system_prompt)
        elif self.llm_provider == "together":
            return await self._call_together(prompt, system_prompt)
        elif self.llm_provider == "gemini":
            return await self._call_gemini(prompt, system_prompt)
        elif self.llm_provider == "ollama":
            return await self._call_ollama(prompt, system_prompt)
        else:
            raise ValueError(f"Unknown LLM provider: {self.llm_provider}. Supported: openai, anthropic, groq, together, gemini, ollama")
    
    async def _call_openai(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call OpenAI API"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.llm_model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling OpenAI: {e}")
            return f"Error: {str(e)}"
    
    async def _call_anthropic(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Anthropic API"""
        try:
            from anthropic import Anthropic
            client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
            
            system = system_prompt or ""
            
            response = client.messages.create(
                model=self.llm_model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=system,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            print(f"Error calling Anthropic: {e}")
            return f"Error: {str(e)}"
    
    async def _call_groq(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Groq API (Free tier: 14,400 requests/day)"""
        try:
            from groq import Groq
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.llm_model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq: {e}")
            return f"Error: {str(e)}"
    
    async def _call_together(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Together AI API (Free: $25 credits)"""
        try:
            import together
            together.api_key = os.getenv("TOGETHER_API_KEY")
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = together.Complete.create(
                model=self.llm_model,
                prompt=self._format_messages(messages),
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response['output']['choices'][0]['text']
        except Exception as e:
            print(f"Error calling Together AI: {e}")
            return f"Error: {str(e)}"
    
    async def _call_gemini(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Google Gemini API (Free tier: 60 requests/minute)"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            
            model = genai.GenerativeModel(self.llm_model)
            
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            response = model.generate_content(
                full_prompt,
                generation_config={
                    "max_output_tokens": self.max_tokens,
                    "temperature": self.temperature
                }
            )
            return response.text
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return f"Error: {str(e)}"
    
    async def _call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Ollama API (100% free, runs locally)"""
        try:
            import aiohttp
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{base_url}/api/generate",
                    json={
                        "model": self.llm_model,
                        "prompt": full_prompt,
                        "options": {
                            "temperature": self.temperature,
                            "num_predict": self.max_tokens
                        }
                    }
                ) as response:
                    result = await response.json()
                    return result.get("response", "")
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return f"Error: {str(e)}"
    
    def _format_messages(self, messages: list) -> str:
        """Format messages for Together AI"""
        formatted = ""
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                formatted += f"System: {content}\n\n"
            elif role == "user":
                formatted += f"User: {content}\n\n"
            elif role == "assistant":
                formatted += f"Assistant: {content}\n\n"
        return formatted.strip()
    
    async def _call_groq(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Groq API (Free tier: 14,400 requests/day)"""
        try:
            from groq import Groq
            client = Groq(api_key=os.getenv("GROQ_API_KEY"))
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = client.chat.completions.create(
                model=self.llm_model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling Groq: {e}")
            return f"Error: {str(e)}"
    
    async def _call_together(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Together AI API (Free: $25 credits)"""
        try:
            import requests
            api_key = os.getenv("TOGETHER_API_KEY")
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = requests.post(
                "https://api.together.xyz/inference",
                json={
                    "model": self.llm_model,
                    "messages": messages,
                    "max_tokens": self.max_tokens,
                    "temperature": self.temperature
                },
                headers={"Authorization": f"Bearer {api_key}"}
            )
            result = response.json()
            return result['output']['choices'][0]['message']['content']
        except Exception as e:
            print(f"Error calling Together AI: {e}")
            return f"Error: {str(e)}"
    
    async def _call_gemini(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Google Gemini API (Free tier: 60 requests/minute)"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            
            model = genai.GenerativeModel(self.llm_model)
            
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            response = model.generate_content(
                full_prompt,
                generation_config={
                    "max_output_tokens": self.max_tokens,
                    "temperature": self.temperature
                }
            )
            return response.text
        except Exception as e:
            print(f"Error calling Gemini: {e}")
            return f"Error: {str(e)}"
    
    async def _call_ollama(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Call Ollama API (100% free, runs locally)"""
        try:
            import aiohttp
            base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{base_url}/api/generate",
                    json={
                        "model": self.llm_model,
                        "prompt": full_prompt,
                        "options": {
                            "temperature": self.temperature,
                            "num_predict": self.max_tokens
                        }
                    }
                ) as response:
                    result = await response.json()
                    return result.get("response", "")
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return f"Error: {str(e)}"
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message"""
        print(f"[{self.name}] [{level}] {message}")

