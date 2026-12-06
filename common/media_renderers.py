from rest_framework.renderers import JSONRenderer

from .r2_media import rewrite_cloudinary_media


class MediaJSONRenderer(JSONRenderer):
    def render(self, data, accepted_media_type=None, renderer_context=None):
        return super().render(rewrite_cloudinary_media(data), accepted_media_type, renderer_context)
