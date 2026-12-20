import time 
import requests
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import (
    ConsoleMetricExporter,
    PeriodicExportingMetricReader
)

metric_reader=PeriodicExportingMetricReader(ConsoleMetricExporter())
metric_provider=MeterProvider(metric_readers=[metric_reader])
meter=metric_provider.get_meter("observability-demo")

request_counter=meter.create_counter(
    name='api.requests',
    unit='1',
    description="API request latency distribution",
)
# buckets into 
latency_histogram=meter.create_histogram(
    name='api.latency',
    unit='ms',
    description='API request latency distribution'
)

CITIES={
    "ahmedabad":(23.03,72.58),
    "mumbai":(19.08,72.88),
    "delhi":(28.61,72.21)
}

def get_weather(city:str, lat:float, lon:float):
    start=time.perf_counter()
    response=requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude":lat,"longitude":lon,"current_weather":True},
        timeout=10,
    )
    latency_ms=(time.process_time_ns()-start)*1000
    request_counter.add(1,{"city":city,"status":response.status_code})
    latency_histogram.record(latency_ms,{"city":city})

    temp=response.json()["current_weather"]["temperature"]
    print(f"{city}:{temp}C ({latency_ms:0f} ms, HTTP {response.status_code})")

if __name__=="__main__":
    for city, (lat,lon) in CITIES.items():
        get_weather(city,lat,lon)
        get_weather(city,lat,lon)

    metric_provider.shutdown()