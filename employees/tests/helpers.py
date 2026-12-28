
from django.urls import reverse

def api_reverse(name, version="v1", **kwargs):

    return reverse(

        name,

        kwargs={
            "version": version,
            **kwargs
        }
    )