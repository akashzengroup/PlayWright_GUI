import re
from playwright.sync_api import expect

def test_google_search(page) :                                                  # Function name start with test_ so pytest will detect it , Page is automatically injected from Playwright
        page.wait_for_timeout(5000)                                             # Wait for 5 seconds to allow the page to load completely
        page.goto("https://www.google.com/ncr")                                 # NCR : no country redirect - This loads google without regional popups. page.goto() tell playwright to open the webpage.
    
        try:
            page.get_by_role("button", name ="Accept all").click(timeout = 5000)         # Google sometimes show a cookie popup. this tries to click "Accept all". if not found , it skips with message.
        except:
            print("no popup to accept")                     
        
        page.get_by_role("combobox",name = "search").fill("playwright Python")           # Find the search box(role=combobox, name = Search) Fill it with "Playwright Python"
        page.keyboard.press("Enter")
        expect(page).to_have_title(re.compile("playwright Python", re.IGNORECASE))      # Wait for the page to load and check if the title contains "playwright Python"
        
        
    
