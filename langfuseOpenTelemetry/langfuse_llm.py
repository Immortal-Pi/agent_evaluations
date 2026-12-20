import os 
import json 
import getpass 
from dotenv import load_dotenv
load_dotenv()


def required_env(name:str) -> str:
    value=os.environ.get(name) or getpass.getpass(f'{name}: ').strip()
    os.environ[name]=value 
    return value 

required_env('LANGFUSE_PUBLIC_KEY')
required_env('LANGFUSE_SECRET_KEY')
required_env('AZURE_OPEN_AI_API_KEY')

os.environ.setdefault('LANGFUSE_HOST','https://us.cloud.langfuse.com')

from langfuse import Langfuse, observe, propagate_attributes
from openai import AzureOpenAI
Langfuse_client=Langfuse()
llm_client=AzureOpenAI(
    api_version=os.environ['AZURE_OPEN_AI_API_VERSION'],
        azure_endpoint=os.environ['AZURE_OPEN_AI_ENDPOINT'],
        api_key=os.environ['AZURE_OPEN_AI_API_KEY'],
)

model_name = "gpt-5.4-mini"
deployment = "gpt-5.4-mini"

TOOLS=[
    {
        'type':'function',
        'function':{
            'name':'get_order_status',
            'description':'Lookup the current status of a customer order by its order ID.',
            'parameters':{
                'type':'object',
                'properties':{
                    'order_id':{'type':'string','description':'Order ID, e.g. ORD-1234'},
                },
                'required':['order_id'],
            },
        },
    }
]

ORDER_DV={
    "ORD-1234":{'status':'shipped','carrier':'BlueDart','eta':'2026-07-21'},
    'ORD-2345':{'status':'processing','carrier':None,'eta':'2026-07-21'}
}

@observe(as_type='tool')
def get_order_status(order_id:str)-> str:
    order=ORDER_DV.get(order_id.upper())
    if not order:
        return json.dumps({'error':f'order {order_id} not found'})
    return json.dumps(order)

@observe(as_type='generation')
def call_openai(messages:list):

    response = llm_client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": "You are a helpful customer support assistant.",
            },
            *messages,
        ],
        tools=TOOLS,
        max_completion_tokens=16384,
        model=deployment
    )
    Langfuse_client.update_current_generation(
        model=model_name,
        output=response.choices[0].message.model_dump(),
        usage_details={
            'input':response.usage.prompt_tokens,
            'output':response.usage.completion_tokens
        },
    )
    return response

@observe()
def support_agent(question:str)->str:
    messages=[{'role':'user','content':question}]

    while True:
        response=call_openai(messages)
        choice=response.choices[0]

        # Azure/OpenAI's equivalent of stop_reason:
        # 'stop' | 'length' | 'tool_calls' | 'content_filter'
        if choice.finish_reason!='tool_calls':
            return choice.message.content

        messages.append(choice.message.model_dump(exclude_none=True))
        for tool_call in choice.message.tool_calls:
            args=json.loads(tool_call.function.arguments)
            result=get_order_status(**args)
            messages.append({
                'role':'tool',
                'tool_call_id':tool_call.id,
                'content':result,
            })
        
           

    


if __name__=='__main__':
    with propagate_attributes(session_id='session-demo-001',user_id='user-aman'):
        print(support_agent('Where is my order ORD-2345?'))
        Langfuse_client.flush()