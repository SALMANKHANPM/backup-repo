import re
import json
import requests
from bs4 import BeautifulSoup

def extract_language_from_html(html_response: str) -> str:
    """
    Extract language code from detectlanguage.com HTML response.
    
    Args:
        html_response: HTML response from detectlanguage.com
        
    Returns:
        Language code (e.g., 'ja') or empty string if not found
    """
    try:
        # Parse HTML
        soup = BeautifulSoup(html_response, 'html.parser')
        
        # Find the pre tag containing JSON
        pre_tag = soup.find('pre')
        if not pre_tag:
            return ""
        
        # Extract JSON content
        json_content = pre_tag.get_text().strip()
        
        # Parse JSON
        data = json.loads(json_content)
        
        # Extract language code from first result
        if data and len(data) > 0:
            return data[0].get('language', '')
        
        return ""
        
    except (json.JSONDecodeError, AttributeError, IndexError, KeyError) as e:
        print(f"Error extracting language: {e}")
        return ""

def detect_language_with_api_key(text: str, api_key: str) -> str:
    """
    Detect language using detectlanguage.com official API (requires API key).
    
    Args:
        text: Text to detect language for
        api_key: Your detectlanguage.com API key
        
    Returns:
        Language code (e.g., 'ja') or empty string if not found
    """
    try:
        url = "https://ws.detectlanguage.com/0.2/detect"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        data = {"q": text}
        
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        
        result = response.json()
        if result.get('data', {}).get('detections'):
            return result['data']['detections'][0].get('language', '')
        
        return ""
        
    except requests.RequestException as e:
        print(f"HTTP request error: {e}")
        return ""
    except Exception as e:
        print(f"Error detecting language: {e}")
        return ""

def debug_detect_language_online(text: str) -> str:
    """
    Debug version that shows response details with updated headers.
    
    Args:
        text: Text to detect language for
        
    Returns:
        Language code (e.g., 'ja') or empty string if not found
    """
    try:
        url = "https://detectlanguage.com/demo"
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Referer': 'https://detectlanguage.com/',
            'Content-Type': 'application/json',
            'Origin': 'https://detectlanguage.com',
            'Sec-GPC': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        
        # Create a session to handle cookies
        session = requests.Session()
        session.headers.update(headers)
        
        # First, GET the main page to establish session
        print("Getting main page...")
        get_response = session.get('https://detectlanguage.com/')
        print(f"GET Status: {get_response.status_code}")
        print(f"GET URL: {get_response.url}")
        
        # Then POST the detection request
        print(f"Posting detection request for: '{text}'")
        data = {"q": text}
        response = session.post(url, json=data)
        print(f"POST Status: {response.status_code}")
        print(f"POST URL: {response.url}")
        
        if response.status_code == 200:
            # Save response to file for debugging
            with open('debug_response.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("Response saved to debug_response.html")
            return extract_language_from_html(response.text)
        else:
            print(f"Error response: {response.text[:500]}")
        
        return ""
        
    except requests.RequestException as e:
        print(f"HTTP request error: {e}")
        return ""
    except Exception as e:
        print(f"Error detecting language: {e}")
        return ""

def detect_language_online(text: str) -> str:
    """
    Detect language using detectlanguage.com demo API with proper headers.
    
    Args:
        text: Text to detect language for
        
    Returns:
        Language code (e.g., 'ja') or empty string if not found
    """
    try:
        url = "https://detectlanguage.com/demo"
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Referer': 'https://detectlanguage.com/',
            'Content-Type': 'application/json',
            'Origin': 'https://detectlanguage.com',
            'Sec-GPC': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
        }
        
        # Create a session to handle cookies
        session = requests.Session()
        session.headers.update(headers)
        
        # First, GET the main page to establish session and get cookies
        get_response = session.get('https://detectlanguage.com/')
        get_response.raise_for_status()
        
        # Try different request formats
        import json
        
        # Method 1: JSON as string
        json_data = json.dumps({"q": text})
        response = session.post(url, data=json_data, headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            return extract_language_from_html(response.text)
        
        # Method 2: JSON with json parameter
        response = session.post(url, json={"q": text})
        
        if response.status_code == 200:
            return extract_language_from_html(response.text)
        
        # Method 3: Form data
        response = session.post(url, data={"q": text}, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        
        if response.status_code == 200:
            return extract_language_from_html(response.text)
        
        print(f"All methods failed. Last status: {response.status_code}")
        return ""
        
    except requests.RequestException as e:
        print(f"HTTP request error: {e}")
        return ""
    except Exception as e:
        print(f"Error detecting language: {e}")
        return ""

def extract_language_regex(html_response: str) -> str:
    """
    Alternative method using regex to extract language code.
    
    Args:
        html_response: HTML response from detectlanguage.com
        
    Returns:
        Language code (e.g., 'ja') or empty string if not found
    """
    try:
        # Find JSON content within pre tags
        json_match = re.search(r'<pre>\s*(\[[^\]]*\])\s*</pre>', html_response, re.DOTALL)
        if not json_match:
            return ""
        
        json_content = json_match.group(1)
        data = json.loads(json_content)
        
        if data and len(data) > 0:
            return data[0].get('language', '')
        
        return ""
        
    except (json.JSONDecodeError, AttributeError, IndexError, KeyError) as e:
        print(f"Error extracting language with regex: {e}")
        return ""

# Test with the provided example
if __name__ == "__main__":
    # Test with static HTML example
    html_response = '''<div class="tab-content" id="nav-tabContent">
  <div class="tab-pane fade show active" id="nav-html" role="tabpanel" aria-labelledby="nav-html-tab">
    <table class="table table-bordered">
  <tr>
    <th style="width: 50%;">Language</th>
    <th style="width: 25%;">Code</th>
    <th style="width: 25%;">Score</th>
  </tr>
    <tr>
      <td>Japanese</td>
      <td>ja</td>
      <td>1</td>
    </tr>
</table>

  </div>
  <div class="tab-pane fade" id="nav-json" role="tabpanel" aria-labelledby="nav-json-tab">
    <div class="p-sm-3">
  <pre>[
  {
    "language": "ja",
    "score": 1
  }
]</pre>
</div>

  </div>
</div>
<nav>
  <div class="nav nav-tabs nav-tabs-bottom" id="nav-tab" role="tablist">
    <a class="nav-item nav-link active" id="nav-html-tab" data-toggle="tab" href="#nav-html" role="tab" aria-controls="nav-html" aria-selected="true">Formatted</a>
    <a class="nav-item nav-link" id="nav-json-tab" data-toggle="tab" href="#nav-json" role="tab" aria-controls="nav-json" aria-selected="false">JSON</a>
  </div>
</nav>'''
    
    # Test both methods with static HTML
    lang_bs = extract_language_from_html(html_response)
    lang_regex = extract_language_regex(html_response)
    
    print(f"Extracted language (BeautifulSoup): {lang_bs}")
    print(f"Extracted language (Regex): {lang_regex}")
    
    # Test online detection
    print("\nTesting online detection...")
    test_text = "こんにちは"
    detected_lang = detect_language_online(test_text)
    print(f"Detected language for '{test_text}': {detected_lang}")