"""Weather Dashboard using Open-Meteo geocoding and current/forecast APIs."""
from pathlib import Path
from datetime import date
from urllib.request import urlopen, Request as URLRequest
from urllib.error import URLError,HTTPError
from common import *
import math
ROOT=Path(__file__).resolve().parent
NAME='WeatherView'
NAV=[('/','Weather search'),('/?demo=1','Offline demo')]
GEOCODE='https://geocoding-api.open-meteo.com/v1/search'
FORECAST='https://api.open-meteo.com/v1/forecast'
CURRENT='temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m,precipitation,is_day'
DAILY='weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset'
CODES={0:('Clear sky','☀'),1:('Mainly clear','☀'),2:('Partly cloudy','⛅'),3:('Overcast','☁'),45:('Fog','☁'),48:('Rime fog','☁'),51:('Light drizzle','🌧'),53:('Moderate drizzle','🌧'),55:('Dense drizzle','🌧'),56:('Freezing drizzle','🌧'),57:('Freezing drizzle','🌧'),61:('Light rain','🌧'),63:('Moderate rain','🌧'),65:('Heavy rain','🌧'),66:('Freezing rain','🌧'),67:('Freezing rain','🌧'),71:('Light snow','❄'),73:('Moderate snow','❄'),75:('Heavy snow','❄'),77:('Snow grains','❄'),80:('Light showers','🌦'),81:('Moderate showers','🌦'),82:('Heavy showers','🌧'),85:('Snow showers','❄'),86:('Heavy snow showers','❄'),95:('Thunderstorm','⛈'),96:('Thunderstorm with hail','⛈'),99:('Thunderstorm with hail','⛈')}
class WeatherError(Exception):pass
def initialize(_path):pass
def get_json(endpoint,params):
    url=endpoint+'?'+urlencode(params)
    try:
        with urlopen(URLRequest(url,headers={'User-Agent':'WeatherView-Academic/1.0','Accept':'application/json'}),timeout=9) as response:
            payload=json.loads(response.read(1000000).decode('utf-8'))
    except (URLError,TimeoutError,OSError,ValueError) as error:
        raise WeatherError('Unable to contact the weather service. Check your internet connection and retry.') from error
    if not isinstance(payload,dict) or payload.get('error'):raise WeatherError('The weather service could not complete this request.')
    return payload
def find_locations(name):
    name=name.strip()
    if not 2<=len(name)<=100:raise ValidationError('Enter a city name or postal code (2–100 characters).')
    data=get_json(GEOCODE,{'name':name,'count':5,'language':'en','format':'json'})
    locations=[]
    for p in data.get('results') or []:
        try:
            lat=float(p['latitude']);lon=float(p['longitude']);id_=int(p['id'])
            if not math.isfinite(lat) or not math.isfinite(lon) or not -90<=lat<=90 or not -180<=lon<=180:continue
            locations.append({'id':id_,'name':str(p['name']),'region':str(p.get('admin1','')),'country':str(p.get('country','')),'latitude':lat,'longitude':lon})
        except (TypeError,KeyError,ValueError):continue
    return locations
def load_weather(loc):
    data=get_json(FORECAST,{'latitude':loc['latitude'],'longitude':loc['longitude'],'current':CURRENT,'daily':DAILY,'timezone':'auto','forecast_days':5,'temperature_unit':'celsius','wind_speed_unit':'kmh','precipitation_unit':'mm'})
    if not isinstance(data.get('current'),dict) or not isinstance(data.get('daily'),dict) or data['current'].get('temperature_2m') is None:
        raise WeatherError('Weather service returned incomplete data. Try again.')
    return data
def condition(code):
    try:return CODES.get(int(code),('Conditions unavailable','—'))
    except (ValueError,TypeError):return ('Conditions unavailable','—')
def metric(value,unit=''):
    if value is None:return '—'
    try:
        n=float(value)
        return (f'{n:.0f}' if n.is_integer() else f'{n:.1f}')+unit if math.isfinite(n) else '—'
    except (ValueError,TypeError):return '—'
def array_value(d,key,i):
    values=d.get(key)
    return values[i] if isinstance(values,list) and len(values)>i else None
def time_text(value):
    return str(value).split('T')[-1][:5] if isinstance(value,str) and 'T' in value else '—'
def format_date(s):
    try:return date.fromisoformat(s).strftime('%a, %d %b')
    except (ValueError,TypeError):return str(s or '—')
def display_name(loc):
    return ', '.join(dict.fromkeys(v for v in [loc['name'],loc.get('region'),loc.get('country')] if v))
def demo_data():
    loc={'id':0,'name':'Sample city','region':'Offline example','country':'','latitude':0,'longitude':0}
    data={'timezone':'Example','current':{'temperature_2m':24.6,'relative_humidity_2m':62,'apparent_temperature':25.1,'weather_code':2,'wind_speed_10m':13.2,'precipitation':0,'is_day':1,'time':'2025-06-01T12:00'},
    'daily':{'time':['2025-06-01','2025-06-02','2025-06-03','2025-06-04','2025-06-05'],'weather_code':[2,1,61,3,0],'temperature_2m_max':[28,30,26,27,29],'temperature_2m_min':[20,21,20,19,20],'precipitation_probability_max':[10,5,72,25,2],'sunrise':['2025-06-01T06:02']*5,'sunset':['2025-06-01T18:40']*5}}
    return loc,data
def weather_cards(loc,data,demo=False):
    c=data['current'];daily=data['daily'];label,icon=condition(c.get('weather_code'))
    metrics=[('Feels like',metric(c.get('apparent_temperature'),'°C')),('Humidity',metric(c.get('relative_humidity_2m'),'%')),('Wind speed',metric(c.get('wind_speed_10m'),' km/h')),('Recent precipitation',metric(c.get('precipitation'),' mm'))]
    metric_cards=''.join(f'<div class="weather-metric"><small>{e(k)}</small><strong>{e(v)}</strong></div>' for k,v in metrics)
    detail=f'<div class="weather-current"><div><h2>{e(display_name(loc))}</h2><div class="temperature">{e(metric(c.get("temperature_2m"),"°C"))} <span style="font-size:38px">{e(icon)}</span></div><p><strong>{e(label)}</strong></p><p class="small">Weather time: {e(str(c.get("time","Unavailable")).replace("T"," "))} · {e(data.get("timezone",""))}</p></div><div class="weather-details">{metric_cards}</div></div>'
    forecast=[]
    for i,day in enumerate((daily.get('time') or [])[:5]):
        title,mark=condition(array_value(daily,'weather_code',i));hi=metric(array_value(daily,'temperature_2m_max',i),'°');lo=metric(array_value(daily,'temperature_2m_min',i),'°')
        rain=metric(array_value(daily,'precipitation_probability_max',i),'%')
        forecast.append(f'<article class="card forecast-card"><h3>{e(format_date(day))}</h3><div class="forecast-icon">{e(mark)}</div><p>{e(title)}</p><strong>{e(hi)} <span class="muted" style="font-size:15px">/ {e(lo)}</span></strong><p>Rain chance: {e(rain)}</p></article>')
    sunrise=time_text(array_value(daily,'sunrise',0));sunset=time_text(array_value(daily,'sunset',0))
    rest='<div class="section"><h2>5-day forecast</h2><div class="forecast-grid">'+''.join(forecast)+'</div></div>' if forecast else '<div class="warning">Forecast details are unavailable.</div>'
    rest+='<div class="grid2">'+card("Sunrise",'<strong class="sun-time">'+e(sunrise)+'</strong>')+card("Sunset",'<strong class="sun-time">'+e(sunset)+'</strong>')+'</div>'
    attribution='<p class="weather-footer">Illustrative data for software demonstration only. Not current weather.</p>' if demo else '<p class="weather-footer">Source: <a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a> weather model data; location search based on GeoNames. Local times and forecast values may change as models update.</p>'
    return detail+rest+attribution
def route(req):
    if req.method!='GET' or req.path!='/':req.respond('Not found.',404,'text/plain; charset=utf-8');return
    q=req.query.get('q','').strip();demo=req.query.get('demo')=='1';error=''
    search=f'<form class="search-form" method="get"><input name="q" value="{e(q)}" placeholder="Search city (e.g. Dharwad, India)" minlength="2" maxlength="100" required><button class="btn" type="submit">Search weather</button><a class="btn secondary" href="/?demo=1">Offline demo</a></form>'
    body=''
    try:
        if demo:
            loc,data=demo_data();body='<div class="warning"><strong>OFFLINE DEMO</strong> · Fictional sample data. Not live weather.</div>'+weather_cards(loc,data,True)
        elif q:
            locations=find_locations(q)
            if not locations:raise WeatherError('No matching city found. Try a longer name or include the country.')
            try:id_=int(req.query.get('place',''))
            except ValueError:id_=None
            loc=next((x for x in locations if x['id']==id_),locations[0])
            options='<div class="location-list">'+''.join(f'<a href="/?{e(urlencode({"q":q,"place":x["id"]}))}" class="{"selected" if x["id"]==loc["id"] else ""}">{e(display_name(x))}</a>' for x in locations)+'</div>'
            refresh=f'<div class="actions section"><a class="btn secondary small" href="/?{e(urlencode({"q":q,"place":loc["id"]}))}">Refresh weather</a></div>'
            body=options+refresh+weather_cards(loc,load_weather(loc))
        else:
            cities=['Dharwad, India','Hubballi, India','Bengaluru, India','Mumbai, India','London, UK']
            body='<div class="hero"><h2>Check weather for any city.</h2><p>Search a city or postal code to see model-based current conditions, wind, humidity and a five-day forecast. No API key needed for this academic demo.</p><div class="quicklinks">'+''.join(f'<a href="/?{e(urlencode({"q":v}))}">{e(v)}</a>' for v in cities)+'</div></div>'+card('No internet?','<p class="muted">Use the clearly labelled offline example to demonstrate the dashboard without live data.</p><a class="btn secondary" href="/?demo=1">Open offline demo</a>')
    except (ValidationError,WeatherError) as exc:
        error=str(exc);body=card('Try another search','<p class="muted">You can use the offline demo while the weather service is unavailable.</p><a class="btn secondary" href="/?demo=1">Open offline demo</a>')
    req.render(page(NAME,'Current conditions & forecast',NAV,'/?demo=1' if demo else '/','Weather dashboard','Search a location to view weather conditions and forecast.',search+body,error=error))
if __name__=='__main__':run(ROOT,route,initialize,8004,'unused.db','Weather Dashboard')
