import requests

URL = f"https://api.themoviedb.org/3/search/movie?query="
headers = {
    "accept": "application/json",
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJlYTg5MThkNzVjOWQ3MTYzNDQ1M2FhNmZlMDFlZWM3MCIsIm5iZiI6MTc1NTEyOTU4NC40OTUwMDAxLCJzdWIiOiI2ODlkMjZmMDczMzVhMzAzY2U2ZDdkOTkiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.jNR2GTOaY0OkNS69cy4_a90K5Q3kpijIC1gth26cPm4",
}

response = requests.get(url=URL, headers=headers)
result = response.json()["results"]
print(result)

for item in result:
    print(item["original_title"], item["release_date"][:4])


