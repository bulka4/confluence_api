import requests as rq
from bs4 import BeautifulSoup as bs
import pandas as pd
import numpy as np
from getpass import getpass
import json
import sys, os


# username = 'mbulka'
# base_url = 'https://confluence.sdl.com'
# password = getpass()

# # generating authentication header and save it to a json file 

def generate_header(username, password):
    base_url = 'https://confluence.sdl.com'
    endpoint = '/rest/pat/latest/tokens'
    json = {
        "name": "tokenName",
        "expirationDuration": 90
    }

    token = rq.post(
        url = base_url + endpoint
        ,json = json
        ,auth = (username, password)
    ).json()['rawToken']
    header = {'Authorization': f'Bearer {token}'}

    with open('header.json', 'w') as file:
        json.dump(header, file)
        
        
with open(r'C:\Users\mbulka\Documents\projects\my_projects\search_engine\confluence_api\header.json', 'r') as file:
    header = json.load(file)
    
# function for converting string such that they can be passed to urls
def process_url(string):
    string = string.replace('%', '%25')
    string = string.replace(' ', '%20')
    string = string.replace('!', '%21')
    string = string.replace("""\"""", '%22')
    string = string.replace('#', '%23')
    string = string.replace('$', '%24')
    string = string.replace('&', '%26')
    string = string.replace("'", '%27')
    string = string.replace('(', '%28')
    string = string.replace(')', '%29')
    string = string.replace('*', '%2A')
    string = string.replace('+', '%2B')
    string = string.replace(',', '%2C')
    string = string.replace('-', '%2D')
    string = string.replace('.', '%2E')
    string = string.replace('/', '%2F')
    return string


# getting info about a confluence page with given title or for a given number of pages
# if no_pages = 'all' then we take info about all pages 
# if space_key is a name of space then this function will return info about only
# pages from that space
# It returns a dataframe with columns: id, title, link, text_content
        
def get_page_info(page_title = None, no_pages = None, space_key = None):
    base_url = 'https://confluence.sdl.com'
    if page_title != None:
        page_title = process_url(page_title)
        response = rq.get(
            url = base_url + f'/rest/api/content?title={page_title}'
            ,headers = header
        ).json()
        
        return response.get('results')[0]
    
    elif no_pages != None:
        pages = {'id': [], 'title': [], 'link': []}
        if no_pages == 'all':
            if space_key != None:
                endpoint = f'/rest/api/content?spaceKey={space_key}'
            else:
                endpoint = '/rest/api/content'
            Continue = True
            while Continue:
                try:
                    response = rq.get(url = base_url + endpoint, headers = header).json()
                    for result in response['results']:
                        pages['id'].append(result['id'])
                        pages['title'].append(result['title'])
                        pages['link'].append(result['_links']['webui'])

                    endpoint = response['_links']['next']
                    if space_key != None:
                        endpoint += f'&spaceKey={space_key}'
                except:
                    Continue = False
        else:
            start = 0
            while no_pages - start >= 25:
                limit = min(no_pages - start, 25)
                if space_key != None:
                    response = rq.get(
                        url = base_url + f'/rest/api/content?limit={limit}&start={start}&spaceKey={space_key}'
                        ,headers = header
                    ).json()
                else:
                    response = rq.get(
                        url = base_url + f'/rest/api/content?limit={limit}&start={start}'
                        ,headers = header
                    ).json()

                for result in response['results']:
                    pages['id'].append(result['id'])
                    pages['title'].append(result['title'])
                    pages['link'].append(result['_links']['webui'])

                start += 25

        return pd.DataFrame(pages)
    
# find space name based on page id
def find_space_name(page_id):
    response = rq.get(url = base_url + f'/rest/api/content/{page_id}', headers = header).json()
    return response['space']['name']

    
# getting all text from confluence page with given id
def get_text_content(page_id):
    response = rq.get(
        url = 'https://confluence.sdl.com' + f'/rest/api/content/{page_id}?expand=body.storage'
        ,headers = header
    ).json()
    soup = bs(response['body']['storage']['value'], 'html.parser')
    text_content = soup.findAll(text = True)
    return ' '.join(text_content)


