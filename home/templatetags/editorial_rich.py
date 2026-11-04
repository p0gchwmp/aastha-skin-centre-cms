"""Presentation choices only; content and destinations remain published CMS data."""
def enrich(content):
    photos = ['skin-hand','sun-care','hair-ritual','skin-texture','care-still','daily-care']
    for concern, photo in zip(content['concerns'],photos):
        concern['image'] = photo
    for exhibit, photo in zip(content['exhibitions'],['skin-hand','sun-care','hair-ritual','care-still','cotton-detail']):
        exhibit['image'] = photo
    for stage, photo in zip(content['care'],['care-still','skin-hand','cotton-detail','daily-care','hair-ritual']):
        stage['image'] = photo
    content['journal_plates'] = [{'article':article,'image':photo} for article,photo in zip(content['journal'],['care-still','sun-care','cotton-detail'])]
