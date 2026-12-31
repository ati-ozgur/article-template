-- Adds Elsevier CRC (ecrc.sty) support on top of the quarto-journals/elsevier format.
-- Reads the `crc:` metadata block and writes the ecrc commands into the preamble.

local function str(v)
  if v == nil then return nil end
  local s = pandoc.utils.stringify(v)
  if s == "" then return nil end
  return s
end

-- Elsevier's logos are not part of the template. Without them the title page has no logos.
local LOGOS = { "elsevier-logo-3p.pdf", "SDlogo-3p.pdf" }
local NO_LOGOS = [[
\makeatletter
\def\elslogo{}
\def\sdlogo{}
\def\reprintline{\parbox[t]{\@tempdima}{\centering\mbox{\footnotesize\@journalname~xx~(xxxx)~xxx-xxx}}}
\makeatother]]

local function exists(name)
  local file = io.open(quarto.utils.resolve_path(name), "rb")
  if file then file:close() end
  return file ~= nil
end

function Meta(meta)
  if not quarto.doc.is_format("latex") then
    return meta
  end

  -- files needed by ecrc.sty (copied next to the generated .tex)
  quarto.doc.add_format_resource("ecrc.sty")
  local has_logos = exists(LOGOS[1]) and exists(LOGOS[2])
  if has_logos then
    for _, logo in ipairs(LOGOS) do
      quarto.doc.add_format_resource(logo)
    end
  else
    quarto.log.warning("elsevier-crc: rendering without Elsevier's logos, see article/README.md")
  end

  local crc = meta["crc"] or {}
  local lines = { "\\usepackage{ecrc}" }
  if not has_logos then
    table.insert(lines, NO_LOGOS)
  end
  local function add(cmd, value)
    if value ~= nil then
      table.insert(lines, "\\" .. cmd .. "{" .. value .. "}")
    end
  end

  add("jid", str(crc["jid"]))
  add("jnltitlelogo", str(crc["journal-logo-text"]))
  add("journalname", str(crc["journal-name"]))
  add("volume", str(crc["volume"]) or "00")
  add("firstpage", str(crc["first-page"]) or "1")
  table.insert(lines, "\\runauth{" .. (str(crc["running-author"]) or "") .. "}")
  add("dochead", str(crc["dochead"]))

  local year = str(crc["copyright-year"])
  local text = str(crc["copyright-text"])
  if year ~= nil and text ~= nil then
    table.insert(lines, "\\CopyrightLine{" .. year .. "}{" .. text .. "}")
  end

  quarto.doc.include_text("in-header", table.concat(lines, "\n"))
  return meta
end
