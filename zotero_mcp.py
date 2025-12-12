# zotero_mcp.py
from fastmcp import FastMCP
import httpx
import os

mcp = FastMCP("zotero")

# Bridge URL - MUST be configured via environment variable
ZOTERO_BRIDGE = os.environ.get("ZOTERO_BRIDGE_URL")
if not ZOTERO_BRIDGE:
    print("ERROR: ZOTERO_BRIDGE_URL environment variable not set!")
    print("Run discover_host.py to find the correct URL, then:")
    print('  export ZOTERO_BRIDGE_URL="http://<HOST_IP>:5555"')
    exit(1)

TIMEOUT = 30.0


@mcp.tool()
async def check_zotero_connection() -> dict:
    """
    Check if the Zotero Bridge server is accessible.

    Use this first to verify connectivity before other operations.
    Returns the bridge URL being used and connection status.
    """
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/health")
            resp.raise_for_status()
            data = resp.json()
            return {
                "success": True,
                "bridge_url": ZOTERO_BRIDGE,
                "zotero_api": data.get("zotero_api", False),
                "better_bibtex": data.get("better_bibtex", False),
                "status": data.get("status", "unknown")
            }
        except httpx.ConnectError:
            return {
                "success": False,
                "bridge_url": ZOTERO_BRIDGE,
                "error": "Cannot connect to Zotero Bridge server. Is it running on Windows?"
            }
        except Exception as e:
            return {
                "success": False,
                "bridge_url": ZOTERO_BRIDGE,
                "error": str(e)
            }


@mcp.tool()
async def search_zotero(query: str) -> dict:
    """
    Search Zotero library for items matching a query.

    Returns a list of items with:
    - key: Zotero item key
    - citekey: Better BibTeX citation key
    - title: Item title
    - abstract: Abstract text (if available)
    - creators: List of authors/creators
    - date: Publication date
    - scannable: ODF scannable cite format for inserting into LibreOffice

    Args:
        query: Search terms (searches titles, authors, abstracts)

    Example:
        search_zotero("Smith 2020")
        search_zotero("climate change")
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/search", params={"q": query})
            resp.raise_for_status()
            return {"success": True, "items": resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge. Is it running on Windows?"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def get_scannable_cite(citekey: str) -> dict:
    """
    Get the ODF scannable cite format for a citation key OR item key.

    Use this when you need to insert a citation into a LibreOffice document.
    The scannable cite format is: {  | (Author et al., Year) |  |  |zu:LIBID:ITEMKEY}

    This format can be converted to/from Zotero citations using the ODF plugin.

    Args:
        citekey: The Better BibTeX citation key (e.g., "smith2020")
                 OR Zotero item key (e.g., "BQXYEY9E")

                 The bridge auto-detects which type based on format:
                 - 8 chars uppercase = item key (direct Zotero API lookup)
                 - Longer/camelCase = citation key (BBT search)

    Returns:
        Scannable cite string ready to insert into document
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/cite/{citekey}")
            resp.raise_for_status()
            return {"success": True, **resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def get_scannable_cites_batch(citekeys: list[str]) -> dict:
    """
    Get scannable cites for multiple citation keys at once.

    More efficient than calling get_scannable_cite multiple times.

    Args:
        citekeys: List of Better BibTeX citation keys OR Zotero item keys (can be mixed)

    Returns:
        List of scannable cites with their citekeys
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.post(
                f"{ZOTERO_BRIDGE}/cite/batch",
                json={"citekeys": citekeys}
            )
            resp.raise_for_status()
            return {"success": True, **resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def get_item_metadata(citekey: str) -> dict:
    """
    Get full metadata for a Zotero item by citation key OR item key.

    Returns CSL-JSON format with all available fields:
    - title, author, date, abstract
    - container-title (journal/book), volume, issue, page
    - DOI, URL, ISBN, ISSN
    - publisher, publisher-place
    - And more depending on item type

    Args:
        citekey: The Better BibTeX citation key (e.g., "smith2020")
                 OR Zotero item key (e.g., "BQXYEY9E")
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/item/{citekey}")
            resp.raise_for_status()
            return {"success": True, "metadata": resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def get_abstract(citekey: str) -> dict:
    """
    Get the abstract for a Zotero item by citation key OR item key.

    Returns just the title and abstract, useful for quick reference
    without fetching full metadata.

    Args:
        citekey: The Better BibTeX citation key (e.g., "smith2020")
                 OR Zotero item key (e.g., "BQXYEY9E")
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/item/{citekey}/abstract")
            resp.raise_for_status()
            return {"success": True, **resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def generate_bibliography(citekeys: list[str], style: str = "apa") -> dict:
    """
    Generate a formatted bibliography from citation keys.

    Args:
        citekeys: List of Better BibTeX citation keys to include
        style: CSL style name. Common options:
               - "apa" (default)
               - "chicago-author-date"
               - "chicago-note-bibliography"
               - "mla"
               - "harvard"
               - "ieee"
               - "vancouver"
               Or any CSL style installed in Zotero

    Returns:
        HTML-formatted bibliography
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.post(
                f"{ZOTERO_BRIDGE}/bibliography",
                json={"citekeys": citekeys, "style": style}
            )
            resp.raise_for_status()
            return {"success": True, **resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def list_collections() -> dict:
    """
    List all Zotero collections.

    Returns collection names and keys that can be used with get_collection_items.
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/collections")
            resp.raise_for_status()
            return {"success": True, "collections": resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


@mcp.tool()
async def get_collection_items(collection_path: str) -> dict:
    """
    Get all items in a Zotero collection as scannable cites.

    Args:
        collection_path: Collection name or path from list_collections

    Returns:
        List of items with titles and scannable cites
    """
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        try:
            resp = await client.get(f"{ZOTERO_BRIDGE}/collection/{collection_path}")
            resp.raise_for_status()
            return {"success": True, **resp.json()}
        except httpx.ConnectError:
            return {"success": False, "error": "Cannot connect to Zotero Bridge"}
        except httpx.HTTPStatusError as e:
            return {"success": False, "error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"success": False, "error": str(e)}


if __name__ == "__main__":
    print(f"Starting Zotero MCP Server")
    print(f"Bridge URL: {ZOTERO_BRIDGE}")
    mcp.run()
