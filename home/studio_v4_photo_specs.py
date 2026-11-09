"""Source-backed screen sizes for the Studio V4 release."""
STUDIO_PHOTOS = (
    "comb-study", "hair-light", "notebook-study", "skin-fold", "sun-study", "water-study",
)
FLAGSHIP_PHOTOS = (
    "care-still", "cotton-detail", "daily-care", "hair-ritual", "hair-texture",
    "skin-daylight", "skin-hand", "skin-texture", "sun-care",
)
GUIDE_PHOTOS = (
    "comb-study", "cotton-detail", "hair-light", "notebook-study",
    "skin-daylight", "skin-hand", "skin-texture",
)
SCREEN_RENDITIONS = {
    "screen": (None, (160, 240, 320, 400, 480, 560, 640, 768, 960), STUDIO_PHOTOS + FLAGSHIP_PHOTOS),
    "screen-guide": (11 / 5, (240, 360, 480, 640, 768, 960), GUIDE_PHOTOS),
    "screen-reading": (5 / 4, (240, 320, 400, 480, 560, 640, 768), GUIDE_PHOTOS),
    "screen-journal": (6 / 5, (160, 240, 320, 400, 480, 560, 640, 672, 720, 960), (
        "skin-hand", "skin-daylight", "skin-texture", "notebook-study",
    )),
    "screen-journal-mobile": (3 / 2, (360, 480, 560, 640, 672, 768, 960), (
        "skin-hand", "skin-daylight", "skin-texture", "notebook-study",
    )),
    "screen-journal-cut": (9 / 5, (160, 240, 320, 400, 480, 560, 640, 720), (
        "skin-hand", "skin-daylight", "skin-texture",
    )),
}
