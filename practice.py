Gallery_dict = [
    {"title": "Batman", "Artist": "Bob Kane", "Tags": ["comic", "superhero"], "description": "A print of Batman", "print_count": 10, "price": 19.99, "tax": 1.99, "id": 0, "image": "Batman.jpeg", "date": "2024-06-01"},
    {"title": "Superman", "Artist": "Jerry Siegel", "Tags": ["comic", "superhero"], "description": "A print of Superman", "print_count": 15, "price": 24.99, "tax": 2.49, "id": 1, "image": "Superman.jpeg", "date": "2024-06-02"},
    {"title": "Spiderman", "Artist": "Stan Lee", "Tags": ["comic", "superhero"], "description": "A print of Spiderman", "print_count": 20, "price": 14.99, "tax": 1.49, "id": 2, "image": "Spiderman.jpeg", "date": "2024-06-03"},
    {"title": "Denji and Reze Singing", "Artist": "Alex Li", "Tags": ["manga", "anime"], "description": "A print of Denji and Reze singing together", "print_count": 5, "price": 29.99, "tax": 2.99, "id": 3, "image": "Denji_and_Reze.jpeg", "date": "2024-06-04"},
    {"title": "Demon Slayer", "Artist": "Koyoharu Gotouge", "Tags": ["manga", "anime"], "description": "A print of the main characters from Demon Slayer", "print_count": 8, "price": 34.99, "tax": 3.49, "id": 4, "image": "Demon_Slayer.jpeg", "date": "2024-06-05"},
    {"title": "One Piece", "Artist": "Eiichiro Oda", "Tags": ["manga", "anime"], "description": "A print of the main characters from One Piece", "print_count": 12, "price": 39.99, "tax": 3.99, "id": 5, "image": "One_Piece.jpeg", "date": "2024-06-06"},
    {"title": "Naruto", "Artist": "Masashi Kishimoto", "Tags": ["manga", "anime"], "description": "A print of the main characters from Naruto", "print_count": 18, "price": 24.99, "tax": 2.49, "id": 6, "image": "Naruto.jpeg", "date": "2024-06-07"},
    {"title": "Attack on Titan", "Artist": "Hajime Isayama", "Tags": ["manga", "anime"], "description": "A print of the main characters from Attack on Titan", "print_count": 10, "price": 29.99, "tax": 2.99, "id": 7, "image": "Attack_on_Titan.jpeg", "date": "2024-06-08"},
    {"title": "My Hero Academia", "Artist": "Kohei Horikoshi", "Tags": ["manga", "anime"], "description": "A print of the main characters from My Hero Academia", "print_count": 14, "price": 34.99, "tax": 3.49, "id": 8, "image": "My_Hero_Academia.jpeg", "date": "2024-06-09"},
]

def Hottest_prints():
    count_list = []
    for item in Gallery_dict:
        count = int(item["print_count"])
        count_list.append(count)
    count_list.sort(reverse=True)

    copy_dict = Gallery_dict
    Hottest_prints = []
    for count in count_list[:3]:
        for item in copy_dict:
            if int(item["print_count"]) == count and item not in Hottest_prints:
                Hottest_prints.append(item)
    return Hottest_prints

def newest_prints():
    date_list = []
    for item in Gallery_dict:
        date = item["date"]
        string = date.replace("-", "")
        date_list.append(string)
    date_list.sort(reverse=True)
    ordered_inventory = []
    for string in date_list:
        for item in Gallery_dict:
            if item["date"].replace("-", "") == string:
                ordered_inventory.append(item)
    return ordered_inventory[:3]

def search_prints(query: str):
    if query:
        filtered_gallery = [artwork for artwork in Gallery_dict if query.lower() in artwork["title"].lower() or query.lower() in artwork["description"].lower() or query.lower() in [tag.lower() for tag in artwork["Tags"]]]
        return filtered_gallery
    else:
        filtered_gallery = Gallery_dict
    return Gallery_dict

    filtered_gallery = Gallery_dict
    if search:
        filtered_gallery = [artwork for artwork in Gallery_dict if search.lower() in artwork["title"].lower() or search.lower() in artwork["description"].lower() or search.lower() in [tag.lower() for tag in artwork["Tags"]]]