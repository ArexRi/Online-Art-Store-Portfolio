#Returns the Gallery in a list ordered by most prints sold
def Hottest_prints(Gallery_dict):
    count_list = []
    for item in Gallery_dict:
        count = int(item["print count"])
        count_list.append(count)
    count_list.sort(reverse=True)

    copy_dict = Gallery_dict
    Hottest_prints = []
    for count in count_list:
        for item in copy_dict:
            if int(item["print count"]) == count and item not in Hottest_prints:
                Hottest_prints.append(item)
    return Hottest_prints[:6]

#Filters and returns the Gallery in a list ordered from recent to oldest based on the date of the print
def newest_prints(Gallery_dict):
    date_list = []
    for item in Gallery_dict:
        date = item["date"]
        date_list.append(date)
    ordered_dates = sorted(date_list, reverse=True)
    ordered_inventory = []
    for date in ordered_dates:
        for item in Gallery_dict:
            if item["date"] == date and item not in ordered_inventory:
                ordered_inventory.append(item)
    return ordered_inventory[:6]

#Takes a query and a Gallery list and returns a filtered list of prints with tags, titles, or descriptions matching the query
def search_prints(Gallery_dict, query: str):
    if query:
        filtered_gallery = [artwork for artwork in Gallery_dict if query.lower() in artwork["title"].lower() or query.lower() in artwork["description"].lower() or query.lower() in [tag.lower() for tag in artwork["Tags"]]]
        return filtered_gallery
    else:
        filtered_gallery = Gallery_dict
    return Gallery_dict

def id_list(Gallery_dict):
    id_list = []
    for item in Gallery_dict:
        id = item["id"]
        id_list.append(id)
    return id_list