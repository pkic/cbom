-- Rewrites relative links to a tag or branch on GitHub, and marks where pages turn to landscape and back.
-- Links in the Markdown are written relative to publications/src/.
-- The tag or branch is set by the build script through the CBOM_TAG variable.
local tag = os.getenv("CBOM_TAG") or "main"
local repo = "https://github.com/pkic/cbom/"

local function normalise(path)
  local parts = {}
  for part in ("publications/src/" .. path):gmatch("[^/]+") do
    if part == ".." then table.remove(parts)
    elseif part ~= "." then table.insert(parts, part) end
  end
  return table.concat(parts, "/")
end

function Link(el)
  local t = el.target
  if t:match("^%a[%w+.-]*:") or t:match("^#") or t:match("^mailto:") then
    return el
  end
  -- Folders use GitHub's tree view, files its blob view.
  local kind = t:match("/$") and "tree/" or "blob/"
  el.target = repo .. kind .. tag .. "/" .. normalise(t)
  return el
end

-- <!-- landscape --> and <!-- portrait --> in the Markdown end one section of the Word file and start
-- another. postprocess.py replaces the marks with section breaks and widens the tables in between.
function RawBlock(el)
  local turn = el.format == "html" and el.text:match("^<!%-%- (%a+) %-%->%s*$")
  if turn == "landscape" or turn == "portrait" then
    return pandoc.RawBlock("openxml", "<w:p><w:r><w:t>@@" .. turn .. "@@</w:t></w:r></w:p>")
  end
end
