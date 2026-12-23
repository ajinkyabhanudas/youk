On the Mac download page, make the main download button give the Intel build of the app, and list the build for Apple's own processors as a second link below it.

The function is `download_page(db, visitor)`. For `"os": "mac"` it returns `{"button": <Intel build url>, "links": [<Apple processor build url>]}`. The Intel build is published with cpu `"x86"`, Apple's with `"arm"`.
