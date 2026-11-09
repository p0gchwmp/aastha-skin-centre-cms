from wagtail.images.image_operations import FillOperation
from wagtail.images.rect import Rect


class StudioPortraitCrop(FillOperation):
    """Encode the mobile portrait's existing 50% / 19% object-fit crop."""

    vary_fields = ()

    def run(self, transform, image):
        width, height = transform.size
        scale = max(self.width / width, self.height / height)
        crop_width, crop_height = self.width / scale, self.height / scale
        left = (width - crop_width) * .5
        top = (height - crop_height) * .19
        crop = Rect(left, top, left + crop_width, top + crop_height).round()
        transform = transform.crop(crop)
        if scale < 1:
            transform = transform.resize((self.width, self.height))
        return transform
