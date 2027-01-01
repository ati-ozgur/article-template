-- Writing advice inside the section files, in English and Turkish:
--
--   ::: {.advice-en}
--   Describe the algorithm so that others can repeat it.
--   :::
--
--   ::: {.advice-tr}
--   Algoritmayı başkalarının tekrarlayabileceği şekilde anlatın.
--   :::
--
-- Options, in _quarto.yml or a profile:
--   advice: true        show the advice in boxes; otherwise it is removed, so that it
--                       cannot reach a journal. Only _quarto-default.yml sets it.
--   advice-lang: en     language to show: en, tr or both
--
-- Any other class that starts with "advice", e.g. a mistyped one, is removed in the same way,
-- but always shown with `advice: true`.
-- scripts/bundle-submission.py lists the advice that is still in the files.

local TITLES = { en = "Writing advice", tr = "Yazım önerisi" }

local show = false
local language = "en"

local function meta(m)
  if m.advice ~= nil then
    show = m.advice == true or pandoc.utils.stringify(m.advice) == "true"
  end
  if m["advice-lang"] then
    language = pandoc.utils.stringify(m["advice-lang"])
  end
  if language ~= "both" and not TITLES[language] then
    quarto.log.warning("advice: advice-lang must be en, tr or both, not '" .. language .. "'")
    language = "both"
  end
end

local function div(el)
  local class = el.classes:find_if(function(c) return c:match("^advice") end)
  if not class then return nil end
  local lang = class:match("^advice%-(%a+)$")
  if not show or (TITLES[lang] and language ~= "both" and language ~= lang) then
    return {}
  end
  return quarto.Callout({ type = "tip", title = TITLES[lang] or class, content = el.content })
end

return {
  { Meta = meta },
  { Div = div },
}
