from app.config import settings


def build_stream_html(
    stream_name: str,
    uuid: str,
    html: str,
    style: str,
    html_md5: str,
    style_md5: str,
) -> str:
    data_url = f"{settings.HOSTNAME.rstrip('/')}/stream/{uuid}/data"

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate">
    <meta http-equiv="Pragma" content="no-cache">
    <meta http-equiv="Expires" content="0">
    <title>Stream {stream_name}</title>
    <script src="https://cdn.jsdelivr.net/npm/mustache@4.2.0/mustache.min.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        html, body {{
            overflow: hidden;
            background-color: transparent;
            width: 100%;
            height: 100%;
        }}
{style}
    </style>
</head>
<body>
<div id="overlay-container"></div>
<script id="overlay-template" type="x-tmpl-mustache">
{html}
</script>
<script>
(function() {{
    let data = null;
    let currentHtmlMd5 = "{html_md5}";
    let currentStyleMd5 = "{style_md5}";
    const templateEl = document.getElementById("overlay-template");
    const container = document.getElementById("overlay-container");
    let templateHtml = templateEl.innerHTML;

    function reloadPage() {{
        window.location.href = window.location.href;
    }}

    function renderOverlay() {{
        if (data) {{
            try {{
                const rendered = Mustache.render(templateHtml, data);
                container.innerHTML = rendered;
            }} catch (e) {{
                console.error("Mustache render error:", e);
            }}
        }}
    }}

    async function fetchData() {{
        try {{
            const response = await fetch("{data_url}", {{
                cache: "no-cache",
                headers: {{
                    "Cache-Control": "no-cache"
                }}
            }});
            if (!response.ok) {{
                console.error("Failed to fetch data:", response.status);
                return;
            }}
            const newData = await response.json();

            if (newData.html_md5 !== currentHtmlMd5 || newData.style_md5 !== currentStyleMd5) {{
                reloadPage();
                return;
            }}

            data = newData;
            renderOverlay();
        }} catch (error) {{
            console.error("Error fetching data:", error);
        }}
    }}

    fetchData();
    setInterval(fetchData, 5000);
}})();
</script>
</body>
</html>"""
