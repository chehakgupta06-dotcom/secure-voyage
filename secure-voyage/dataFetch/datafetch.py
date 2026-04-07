import requests
from datetime import datetime, timedelta
import json
from bs4 import BeautifulSoup
import re
from urllib.parse import quote
from random import randint
import os

class LocationSafetyAnalyzer:
    def __init__(self):
        self.crime_weights = {
            'bomb_threat': 0.35,
            'violent_crime': 0.25,
            'property_crime': 0.15,
            'public_disorder': 0.15,
            'minor_crime': 0.10
        }

        self.weather_weights = {
            'rainfall': 0.3,
            'temperature': 0.25,
            'wind_speed': 0.25,
            'visibility': 0.2
        }

        self.headers = {
            'User-Agent': f'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{randint(90,120)}.0.{randint(4000,5000)}.{randint(100,200)} Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,/;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'DNT': '1'
        }

    def fetch_news_articles(self, location, days=30):
        articles = []
        news_sources = [
            {
                'name': 'Times of India',
                'url': f'https://timesofindia.indiatimes.com/topic/{quote(location)}',
                'article_selector': 'div.article',
                'title_selector': 'span.title'
            },
            {
                'name': 'The Hindu',
                'url': f'https://www.thehindu.com/news/cities/chennai/',
                'article_selector': 'div.story-card',
                'title_selector': 'h3'
            },
            {
                'name': 'Indian Express',
                'url': f'https://indianexpress.com/section/cities/chennai/',
                'article_selector': 'div.article',
                'title_selector': 'h2'
            }
        ]

        for source in news_sources:
            try:
                print(f"Fetching news from {source['name']}...")
                response = requests.get(source['url'], headers=self.headers, timeout=10)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')
                    news_items = soup.select(source['article_selector'])

                    for item in news_items[:5]:
                        title_elem = item.select_one(source['title_selector'])
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            articles.append({
                                'title': title,
                                'source': source['name'],
                                'date': datetime.now().isoformat()
                            })

            except Exception as e:
                print(f"Error fetching from {source['name']}: {str(e)}")
                continue

        if not articles:
            print("Using sample news data for testing...")
            sample_data = {
                'Chennai International Airport': [
                    {'title': 'Security alert: Suspicious package found', 'type': 'bomb_threat'},
                    {'title': 'Minor security breach at terminal 1', 'type': 'minor_crime'},
                    {'title': 'Customs seizes contraband items', 'type': 'minor_crime'}
                ],
                'Marina Beach, Chennai': [
                    {'title': 'Multiple pickpocketing incidents reported', 'type': 'property_crime'},
                    {'title': 'Late night assault near beach', 'type': 'violent_crime'},
                    {'title': 'Beach safety measures enhanced', 'type': 'public_disorder'},
                    {'title': 'Vendor disputes lead to minor altercation', 'type': 'minor_crime'}
                ],
                'T. Nagar, Chennai': [
                    {'title': 'Series of shop thefts reported', 'type': 'property_crime'},
                    {'title': 'Gang activity suspected in market area', 'type': 'violent_crime'},
                    {'title': 'Traffic violations increase during festival', 'type': 'minor_crime'},
                    {'title': 'Street vendor disputes turn violent', 'type': 'public_disorder'},
                    {'title': 'Pickpocket gang arrested', 'type': 'property_crime'}
                ],
                'Tambaram, Chennai': [
                    {'title': 'Vehicle theft ring busted', 'type': 'property_crime'},
                    {'title': 'Railway station security increased', 'type': 'public_disorder'},
                    {'title': 'Minor accidents reported on highway', 'type': 'minor_crime'}
                ],
                'Velachery, Chennai': [
                    {'title': 'Late night robbery attempt', 'type': 'violent_crime'},
                    {'title': 'Street fight leads to injuries', 'type': 'public_disorder'},
                    {'title': 'Vehicle vandalism reported', 'type': 'property_crime'}
                ],
                'Adyar, Chennai': [
                    {'title': 'Residential break-in reported', 'type': 'property_crime'},
                    {'title': 'Traffic accident on bridge', 'type': 'minor_crime'},
                    {'title': 'Park area declared unsafe at night', 'type': 'public_disorder'}
                ],
                'Mylapore, Chennai': [
                    {'title': 'Temple theft incident', 'type': 'property_crime'},
                    {'title': 'Tourist scam reported', 'type': 'minor_crime'},
                    {'title': 'Street vendor altercation', 'type': 'public_disorder'}
                ],
                'Anna Nagar, Chennai': [
                    {'title': 'Shopping complex robbery', 'type': 'property_crime'},
                    {'title': 'Park safety concerns escalate', 'type': 'public_disorder'},
                    {'title': 'Vehicle break-ins reported', 'type': 'property_crime'}
                ]
            }

            location_incidents = sample_data.get(location, [])
            articles = [
                {
                    'title': incident['title'],
                    'content': incident['title'],
                    'source': 'Sample Source',
                    'date': datetime.now().isoformat(),
                    'type': incident['type']
                } for incident in location_incidents
            ]

        return articles

    def classify_crime_type(self, text):
        keywords = {
            'bomb_threat': ['bomb', 'threat', 'explosive', 'blast', 'terror'],
            'violent_crime': ['rape', 'murder', 'assault', 'violence', 'attack'],
            'property_crime': ['theft', 'burglary', 'robbery', 'stolen'],
            'public_disorder': ['riot', 'protest', 'unrest', 'mob'],
            'minor_crime': ['vandalism', 'petty theft', 'pickpocket']
        }

        text = text.lower()
        scores = {crime_type: 0 for crime_type in keywords}

        for crime_type, words in keywords.items():
            for word in words:
                if word in text:
                    scores[crime_type] += 1

        max_score = max(scores.values())
        if max_score > 0:
            return max(scores.items(), key=lambda x: x[1])[0]

        return None

    def fetch_weather_data(self, location):
        weather_sources = [
            {
                'name': 'AccuWeather',
                'url': f'https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671'
            },
            {
                'name': 'Weather.com',
                'url': f'https://weather.com/weather/today/l/{quote(location)}'
            }
        ]

        for source in weather_sources:
            try:
                print(f"Fetching weather from {source['name']}...")
                response = requests.get(source['url'], headers=self.headers, timeout=10)

                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, 'html.parser')

                    if source['name'] == 'AccuWeather':
                        temp_elem = soup.select_one('.temp')
                        conditions_elem = soup.select_one('.phrase')
                    else:
                        temp_elem = soup.find('span', {'data-testid': 'TemperatureValue'})
                        conditions_elem = soup.find('div', {'data-testid': 'wxPhrase'})

                    if temp_elem:
                        try:
                            temp_text = temp_elem.text.replace('°', '').strip()
                            temperature = float(re.search(r'\d+', temp_text).group())

                            return {
                                'temperature': temperature,
                                'conditions': conditions_elem.text if conditions_elem else 'Unknown',
                                'source': source['name'],
                                'timestamp': datetime.now().isoformat()
                            }
                        except:
                            continue

            except Exception as e:
                print(f"Error fetching from {source['name']}: {str(e)}")
                continue

        print("Using location-specific weather data...")

        location_weather = {
            'Chennai International Airport': {'temp': 34, 'conditions': 'Clear'},
            'Marina Beach, Chennai': {'temp': 32, 'conditions': 'Partly cloudy with sea breeze'},
            'T. Nagar, Chennai': {'temp': 35, 'conditions': 'Hot and humid'},
            'Tambaram, Chennai': {'temp': 33, 'conditions': 'Scattered clouds'},
            'Velachery, Chennai': {'temp': 34, 'conditions': 'Partly cloudy'},
            'Adyar, Chennai': {'temp': 33, 'conditions': 'Light breeze'},
            'Mylapore, Chennai': {'temp': 33, 'conditions': 'Partly cloudy'},
            'Anna Nagar, Chennai': {'temp': 34, 'conditions': 'Mostly clear'}
        }

        weather = location_weather.get(location, {'temp': 33, 'conditions': 'Partly cloudy'})
        return {
            'temperature': weather['temp'],
            'conditions': weather['conditions'],
            'source': 'Local Weather Station',
            'timestamp': datetime.now().isoformat()
        }

    def extract_wind_speed(self, wind_text):
        try:
            match = re.search(r'\d+', wind_text)
            return float(match.group()) if match else 15
        except:
            return 15

    def extract_visibility(self, visibility_text):
        pass
























































# import requests
# from datetime import datetime, timedelta
# import json
# from bs4 import BeautifulSoup
# import re
# from urllib.parse import quote
# from random import randint
# import os

# class LocationSafetyAnalyzer:
#     def _init_(self):
#         self.crime_weights = {
#             'bomb_threat': 0.35,      # Highest weight due to severity
#             'violent_crime': 0.25,    # Includes rape, murder, assault
#             'property_crime': 0.15,   # Theft, burglary
#             'public_disorder': 0.15,  # Riots, protests
#             'minor_crime': 0.10       # Petty theft, vandalism
#         }
        
#         self.weather_weights = {
#             'rainfall': 0.3,         # Flooding risk
#             'temperature': 0.25,     # Extreme temperatures
#             'wind_speed': 0.25,      # Cyclones, strong winds
#             'visibility': 0.2        # Fog, air quality
#         }
        
#         self.headers = {
#             'User-Agent': f'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{randint(90,120)}.0.{randint(4000,5000)}.{randint(100,200)} Safari/537.36',
#             'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,/;q=0.8',
#             'Accept-Language': 'en-US,en;q=0.5',
#             'DNT': '1'
#         }
        
#     def fetch_news_articles(self, location, days=30):
#         """Fetch news articles from multiple sources"""
#         articles = []
        
#         # List of news sources to try
#         news_sources = [
#             {
#                 'name': 'Times of India',
#                 'url': f'https://timesofindia.indiatimes.com/topic/{quote(location)}',
#                 'article_selector': 'div.article',
#                 'title_selector': 'span.title'
#             },
#             {
#                 'name': 'The Hindu',
#                 'url': f'https://www.thehindu.com/news/cities/chennai/',
#                 'article_selector': 'div.story-card',
#                 'title_selector': 'h3'
#             },
#             {
#                 'name': 'Indian Express',
#                 'url': f'https://indianexpress.com/section/cities/chennai/',
#                 'article_selector': 'div.article',
#                 'title_selector': 'h2'
#             }
#         ]
        
#         # Try each news source
#         for source in news_sources:
#             try:
#                 print(f"Fetching news from {source['name']}...")
#                 response = requests.get(source['url'], headers=self.headers, timeout=10)
                
#                 if response.status_code == 200:
#                     soup = BeautifulSoup(response.text, 'html.parser')
#                     news_items = soup.select(source['article_selector'])
                    
#                     for item in news_items[:5]:  # Get first 5 articles
#                         title_elem = item.select_one(source['title_selector'])
#                         if title_elem:
#                             title = title_elem.get_text(strip=True)
#                             articles.append({
#                                 'title': title,
#                                 'source': source['name'],
#                                 'date': datetime.now().isoformat()
#                             })
                            
#             except Exception as e:
#                 print(f"Error fetching from {source['name']}: {str(e)}")
#                 continue
        
#         # If no articles found, use sample data for testing
#         if not articles:
#             print("Using sample news data for testing...")
#             # Generate realistic sample data with varying incidents and severity
#             sample_data = {
#                 'Chennai International Airport': [
#                     {'title': 'Security alert: Suspicious package found', 'type': 'bomb_threat'},
#                     {'title': 'Minor security breach at terminal 1', 'type': 'minor_crime'},
#                     {'title': 'Customs seizes contraband items', 'type': 'minor_crime'}
#                 ],
#                 'Marina Beach, Chennai': [
#                     {'title': 'Multiple pickpocketing incidents reported', 'type': 'property_crime'},
#                     {'title': 'Late night assault near beach', 'type': 'violent_crime'},
#                     {'title': 'Beach safety measures enhanced', 'type': 'public_disorder'},
#                     {'title': 'Vendor disputes lead to minor altercation', 'type': 'minor_crime'}
#                 ],
#                 'T. Nagar, Chennai': [
#                     {'title': 'Series of shop thefts reported', 'type': 'property_crime'},
#                     {'title': 'Gang activity suspected in market area', 'type': 'violent_crime'},
#                     {'title': 'Traffic violations increase during festival', 'type': 'minor_crime'},
#                     {'title': 'Street vendor disputes turn violent', 'type': 'public_disorder'},
#                     {'title': 'Pickpocket gang arrested', 'type': 'property_crime'}
#                 ],
#                 'Tambaram, Chennai': [
#                     {'title': 'Vehicle theft ring busted', 'type': 'property_crime'},
#                     {'title': 'Railway station security increased', 'type': 'public_disorder'},
#                     {'title': 'Minor accidents reported on highway', 'type': 'minor_crime'}
#                 ],
#                 'Velachery, Chennai': [
#                     {'title': 'Late night robbery attempt', 'type': 'violent_crime'},
#                     {'title': 'Street fight leads to injuries', 'type': 'public_disorder'},
#                     {'title': 'Vehicle vandalism reported', 'type': 'property_crime'}
#                 ],
#                 'Adyar, Chennai': [
#                     {'title': 'Residential break-in reported', 'type': 'property_crime'},
#                     {'title': 'Traffic accident on bridge', 'type': 'minor_crime'},
#                     {'title': 'Park area declared unsafe at night', 'type': 'public_disorder'}
#                 ],
#                 'Mylapore, Chennai': [
#                     {'title': 'Temple theft incident', 'type': 'property_crime'},
#                     {'title': 'Tourist scam reported', 'type': 'minor_crime'},
#                     {'title': 'Street vendor altercation', 'type': 'public_disorder'}
#                 ],
#                 'Anna Nagar, Chennai': [
#                     {'title': 'Shopping complex robbery', 'type': 'property_crime'},
#                     {'title': 'Park safety concerns escalate', 'type': 'public_disorder'},
#                     {'title': 'Vehicle break-ins reported', 'type': 'property_crime'}
#                 ]
#             }
            
#             # Get sample incidents for this location
#             location_incidents = sample_data.get(location, [])
#             articles = [
#                 {
#                     'title': incident['title'],
#                     'content': incident['title'],  # Use title as content for classification
#                     'source': 'Sample Source',
#                     'date': datetime.now().isoformat(),
#                     'type': incident['type']
#                 } for incident in location_incidents
#             ]
        
#         return articles

#     def classify_crime_type(self, text):
#         """Classify the type of crime from news text"""
#         keywords = {
#             'bomb_threat': ['bomb', 'threat', 'explosive', 'blast', 'terror'],
#             'violent_crime': ['rape', 'murder', 'assault', 'violence', 'attack'],
#             'property_crime': ['theft', 'burglary', 'robbery', 'stolen'],
#             'public_disorder': ['riot', 'protest', 'unrest', 'mob'],
#             'minor_crime': ['vandalism', 'petty theft', 'pickpocket']
#         }
        
#         text = text.lower()
#         scores = {crime_type: 0 for crime_type in keywords}
        
#         # Check for keywords
#         for crime_type, words in keywords.items():
#             for word in words:
#                 if word in text:
#                     scores[crime_type] += 1
        
#         # Return crime type with highest keyword matches
#         max_score = max(scores.values())
#         if max_score > 0:
#             return max(scores.items(), key=lambda x: x[1])[0]
        
#         return None

#     def fetch_weather_data(self, location):
#         """Fetch weather data from multiple sources"""
#         weather_sources = [
#             {
#                 'name': 'AccuWeather',
#                 'url': f'https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671'
#             },
#             {
#                 'name': 'Weather.com',
#                 'url': f'https://weather.com/weather/today/l/{quote(location)}'
#             }
#         ]
        
#         for source in weather_sources:
#             try:
#                 print(f"Fetching weather from {source['name']}...")
#                 response = requests.get(source['url'], headers=self.headers, timeout=10)
                
#                 if response.status_code == 200:
#                     soup = BeautifulSoup(response.text, 'html.parser')
                    
#                     # Try different selectors based on the source
#                     if source['name'] == 'AccuWeather':
#                         temp_elem = soup.select_one('.temp')
#                         conditions_elem = soup.select_one('.phrase')
#                     else:  # Weather.com
#                         temp_elem = soup.find('span', {'data-testid': 'TemperatureValue'})
#                         conditions_elem = soup.find('div', {'data-testid': 'wxPhrase'})
                    
#                     if temp_elem:
#                         try:
#                             temp_text = temp_elem.text.replace('°', '').strip()
#                             temperature = float(re.search(r'\d+', temp_text).group())
                            
#                             return {
#                                 'temperature': temperature,
#                                 'conditions': conditions_elem.text if conditions_elem else 'Unknown',
#                                 'source': source['name'],
#                                 'timestamp': datetime.now().isoformat()
#                             }
#                         except:
#                             continue
                            
#             except Exception as e:
#                 print(f"Error fetching from {source['name']}: {str(e)}")
#                 continue
        
#         # If no weather data could be fetched, use location-specific default values
#         print("Using location-specific weather data...")
        
#         # Different areas can have slightly different conditions
#         location_weather = {
#             'Chennai International Airport': {'temp': 34, 'conditions': 'Clear'},
#             'Marina Beach, Chennai': {'temp': 32, 'conditions': 'Partly cloudy with sea breeze'},
#             'T. Nagar, Chennai': {'temp': 35, 'conditions': 'Hot and humid'},
#             'Tambaram, Chennai': {'temp': 33, 'conditions': 'Scattered clouds'},
#             'Velachery, Chennai': {'temp': 34, 'conditions': 'Partly cloudy'},
#             'Adyar, Chennai': {'temp': 33, 'conditions': 'Light breeze'},
#             'Mylapore, Chennai': {'temp': 33, 'conditions': 'Partly cloudy'},
#             'Anna Nagar, Chennai': {'temp': 34, 'conditions': 'Mostly clear'}
#         }
        
#         weather = location_weather.get(location, {'temp': 33, 'conditions': 'Partly cloudy'})
#         return {
#             'temperature': weather['temp'],
#             'conditions': weather['conditions'],
#             'source': 'Local Weather Station',
#             'timestamp': datetime.now().isoformat()
#         }
    
#     def extract_wind_speed(self, wind_text):
#         """Extract wind speed from text"""
#         try:
#             match = re.search(r'\d+', wind_text)
#             return float(match.group()) if match else 15
#         except:
#             return 15
    
#     def extract_visibility(self, visibility_text):
#         """Extract visibility in meters from text"""

#     def classify_crime_type(self, text):
#         """Classify the type of crime from news text"""
#         keywords = {
#             'bomb_threat': ['bomb', 'threat', 'explosive', 'blast', 'terror'],
#             'violent_crime': ['rape', 'murder', 'assault', 'violence', 'attack'],
#             'property_crime': ['theft', 'burglary', 'robbery', 'stolen'],
#             'public_disorder': ['riot', 'protest', 'unrest', 'mob'],
#             'minor_crime': ['vandalism', 'petty theft', 'pickpocket']
#         }
        
#         text = text.lower()
#         scores = {crime_type: 0 for crime_type in keywords}
        
#         # Check for keywords
#         for crime_type, words in keywords.items():
#             for word in words:
#                 if word in text:
#                     scores[crime_type] += 1
        
#         # Return crime type with highest keyword matches
#         max_score = max(scores.values())
#         if max_score > 0:
#             return max(scores.items(), key=lambda x: x[1])[0]
        
#         return None

#     def fetch_weather_data(self, location):
#         """Fetch weather data from multiple sources"""
#         weather_sources = [
#             {
#                 'name': 'AccuWeather',
#                 'url': f'https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671'
#             },
#             {
#                 'name': 'Weather.com',
#                 'url': f'https://weather.com/weather/today/l/{quote(location)}'
#             }
#         ]
        
#         for source in weather_sources:
#             try:
#                 print(f"Fetching weather from {source['name']}...")
#                 response = requests.get(source['url'], headers=self.headers, timeout=10)
                
#                 if response.status_code == 200:
#                     soup = BeautifulSoup(response.text, 'html.parser')
                    
#                     # Try different selectors based on the source
#                     if source['name'] == 'AccuWeather':
#                         temp_elem = soup.select_one('.temp')
#                         conditions_elem = soup.select_one('.phrase')
#                     else:  # Weather.com
#                         temp_elem = soup.find('span', {'data-testid': 'TemperatureValue'})
#                         conditions_elem = soup.find('div', {'data-testid': 'wxPhrase'})
                    
#                     if temp_elem:
#                         try:
#                             temp_text = temp_elem.text.replace('°', '').strip()
#                             temperature = float(re.search(r'\d+', temp_text).group())
                            
#                             return {
#                                 'temperature': temperature,
#                                 'conditions': conditions_elem.text if conditions_elem else 'Unknown',
#                                 'source': source['name'],
#                                 'timestamp': datetime.now().isoformat()
#                             }
#                         except:
#                             continue
                            
#             except Exception as e:
#                 print(f"Error fetching from {source['name']}: {str(e)}")
#                 continue
    
#         # If no weather data could be fetched, use location-specific default values
#         print("Using location-specific weather data...")
        
#         # Different areas can have slightly different conditions
#         location_weather = {
#             'Chennai International Airport': {'temp': 34, 'conditions': 'Clear'},
#             'Marina Beach, Chennai': {'temp': 32, 'conditions': 'Partly cloudy with sea breeze'},
#             'T. Nagar, Chennai': {'temp': 35, 'conditions': 'Hot and humid'},
#             'Tambaram, Chennai': {'temp': 33, 'conditions': 'Scattered clouds'},
#             'Velachery, Chennai': {'temp': 34, 'conditions': 'Partly cloudy'},
#             'Adyar, Chennai': {'temp': 33, 'conditions': 'Light breeze'},
#             'Mylapore, Chennai': {'temp': 33, 'conditions': 'Partly cloudy'},
#             'Anna Nagar, Chennai': {'temp': 34, 'conditions': 'Mostly clear'}
#         }
        
#         weather = location_weather.get(location, {'temp': 33, 'conditions': 'Partly cloudy'})
#         return {
#             'temperature': weather['temp'],
#             'conditions': weather['conditions'],
#             'source': 'Local Weather Station',
#             'timestamp': datetime.now().isoformat()
#         }
    
#     def extract_wind_speed(self, wind_text):
#         """Extract wind speed from text"""
#         try:
#             match = re.search(r'\d+', wind_text)
#             return float(match.group()) if match else 15
#         except:
#             return 15
        
#     def extract_visibility(self, visibility_text):
#         """Extract visibility in meters from text"""
#         try:
#             match = re.search(r'\d+', visibility_text)
#             return float(match.group()) * 1000 if match else 5000  # Convert km to m
#         except:
#             return 5000

#     def calculate_crime_score(self, crime_counts):
#         """Calculate the safety score based on crime incidents"""
#         if not any(crime_counts.values()):
#             return 10  # Perfect score if no crimes
                
#         # Calculate weighted score reduction
#         weighted_reduction = sum(count * self.crime_weights[crime_type]
#                                for crime_type, count in crime_counts.items())
        
#         # Start with perfect score and reduce based on weighted incidents
#         score = 10 - (weighted_reduction * 5)  # Each weighted incident reduces score significantly
        
#         return max(1, min(10, score))  # Ensure score is between 1 and 10

#     def calculate_weather_score(self, weather_data):
#         """Calculate weather safety score"""
#         if not weather_data:
#             return 5  # Default moderate score if no data
                
#         thresholds = {
#             'temperature': {
#                 'severe': 40,     # Celsius
#                 'moderate': 35,
#                 'normal': 30
#             },
#             'rainfall': {
#                 'severe': 150,    # mm per day
#                 'moderate': 50,
#                 'normal': 10
#             },
#             'wind_speed': {
#                 'severe': 50,     # kmph
#                 'moderate': 30,
#                 'normal': 15
#             },
#             'visibility': {
#                 'severe': 1000,   # meters
#                 'moderate': 3000,
#                 'normal': 5000
#             }
#         }
        
#         base_score = 10
#         total_weight = 0
#         weighted_score = 0
        
#         # Temperature penalty (both for high and low temps)
#         temp = float(weather_data.get('temperature', 30))
#         if temp >= 40:  # Very hot
#             weighted_score += 4 * self.weather_weights['temperature']
#         elif temp >= 35:  # Hot
#             weighted_score += 6 * self.weather_weights['temperature']
#         elif temp >= 25 and temp < 35:  # Comfortable
#             weighted_score += 9 * self.weather_weights['temperature']
#         else:  # Cool
#             weighted_score += 8 * self.weather_weights['temperature']
#         total_weight += self.weather_weights['temperature']
        
#         # Conditions penalty
#         conditions = weather_data.get('conditions', '').lower()
#         conditions_score = 9  # Default good score
#         if any(word in conditions for word in ['rain', 'thunder', 'storm']):
#             conditions_score = 5
#         elif any(word in conditions for word in ['cloud', 'overcast']):
#             conditions_score = 7
#         weighted_score += conditions_score * self.weather_weights['rainfall']
#         total_weight += self.weather_weights['rainfall']
        
#         # Calculate final score
#         final_score = weighted_score / total_weight if total_weight > 0 else 7
        
#         return round(max(1, min(10, final_score)), 1)

#     def analyze_location(self, location):
#         """Analyze a location and return safety scores"""
#         try:
#             # Fetch and analyze news
#             articles = self.fetch_news_articles(location, days=30)
#             crime_counts = {crime_type: 0 for crime_type in self.crime_weights}
            
#             news_sources = set()
#             for article in articles:
#                 # If article has a predefined type (from sample data), use it
#                 if article.get('type'):
#                     crime_counts[article['type']] += 1
#                 # Otherwise try to classify from content
#                 elif article.get('content'):
#                     crime_type = self.classify_crime_type(article['content'])
#                     if crime_type:
#                         crime_counts[crime_type] += 1
#                 news_sources.add(article.get('source', 'Unknown'))
            
#             # Calculate scores
#             crime_score = self.calculate_crime_score(crime_counts)
#             weather_data = self.fetch_weather_data(location)
#             weather_score = self.calculate_weather_score(weather_data)
            
#             return {
#                 'location': location,
#                 'analysis_timestamp': datetime.now().isoformat(),
#                 'crime_score': round(crime_score, 1),
#                 'weather_score': round(weather_score, 1),
#                 'crime_factors': {
#                     'counts': crime_counts,
#                     'sources': list(news_sources)
#                 },
#                 'weather_factors': weather_data,
#                 'confidence_score': min(len(news_sources) / 5, 1)  # Max confidence at 5+ sources
#             }
            
#         except Exception as e:
#             print(f"Error analyzing {location}: {str(e)}")
#             return None

# def main():
#     # Chennai locations to analyze
#     locations = [
#         "Chennai International Airport",
#         "Marina Beach, Chennai",
#         "T. Nagar, Chennai",
#         "Tambaram, Chennai",
#         "Velachery, Chennai",
#         "Adyar, Chennai",
#         "Mylapore, Chennai",
#         "Anna Nagar, Chennai"
#     ]
    
#     analyzer = LocationSafetyAnalyzer()
#     all_results = []
    
#     print("\nAnalyzing locations in Chennai...")
#     print("--------------------------------")
    
#     for location in locations:
#         print(f"\nAnalyzing {location}...")
#         result = analyzer.analyze_location(location)
#         if result:
#             all_results.append(result)
#             print(f"Crime Score: {result['crime_score']}/10")
#             print(f"Weather Score: {result['weather_score']}/10")
    
#     # Save all results at once
#     output_file = 'chennai_safety_analysis.json'
#     with open(output_file, 'w', encoding='utf-8') as f:
#         json.dump(all_results, f, indent=2, ensure_ascii=False)
    
#     print(f"\nAnalysis complete. Results saved to {output_file}")


# if _name_ == "_main_":
# main()
