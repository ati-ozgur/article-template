-- LaTeX: replace Pandoc's longtable with an unbreakable tabular in an adjustbox, inside a
-- normal table float. Tables are only shrunk when wider than the text or taller than the page.
-- Cells stay Pandoc inlines, so citations and maths in them still work.
-- Tables that should break across pages: {#tbl-x .longtable}
-- Figures: images with a fixed size (e.g. Mermaid's fig-width in inches) are shrunk in the same
-- way. Quarto itself only limits images without an explicit size.
-- Tables without a label inside a callout, e.g. the writing advice, are replaced too: after a
-- longtable in a callout, the rest of the page stays empty.
-- Opt out for the whole document or one profile with "fit-tables: false" / "fit-figures: false".
if not quarto.doc.is_format("latex") then return {} end

local fit_tables, fit_figures = true, true
local LIMITS = "max width=\\linewidth,max totalheight=0.8\\textheight"
local ALIGN = { AlignRight = "r", AlignCenter = "c" }
local RAGGED = { AlignRight = "\\raggedleft", AlignCenter = "\\centering" }

local function raw(s) return pandoc.RawInline("latex", s) end

local function column(spec, ncol)
  local align, width = spec[1], spec[2]
  if not width or width == 0 then return ALIGN[align] or "l" end
  return string.format(">{%s\\arraybackslash}p{\\dimexpr %.4f\\linewidth-%.4f\\tabcolsep\\relax}",
    RAGGED[align] or "\\raggedright", width, 2 * (ncol - 1) * width)
end

local function simple(tbl)
  local ok = #tbl.foot.rows == 0
  tbl:walk({ Cell = function(c) if c.row_span > 1 or c.col_span > 1 then ok = false end end })
  for _, body in ipairs(tbl.bodies) do
    for _, row in ipairs(body.body) do
      for _, c in ipairs(row.cells) do if c.row_span > 1 or c.col_span > 1 then ok = false end end
    end
  end
  return ok
end

local function fit(tbl)
  if not simple(tbl) then return nil end -- merged cells / footers: leave to Pandoc
  local out = pandoc.Inlines({})
  local specs = {}
  for i, s in ipairs(tbl.colspecs) do specs[i] = column(s, #tbl.colspecs) end
  out:insert(raw("\\begin{tabular}{@{}c@{}}\\begin{adjustbox}{" .. LIMITS .. "}%\n"
    .. "\\begin{fittabular}{@{}" .. table.concat(specs) .. "@{}}\n\\toprule\n"))
  local function rows(list)
    for _, row in ipairs(list) do
      for i, cell in ipairs(row.cells) do
        if i > 1 then out:insert(raw(" & ")) end
        out:extend(pandoc.utils.blocks_to_inlines(cell.contents))
      end
      out:insert(raw(" \\\\\n"))
    end
  end
  if #tbl.head.rows > 0 then
    rows(tbl.head.rows)
    out:insert(raw("\\midrule\n"))
  end
  for _, body in ipairs(tbl.bodies) do rows(body.body) end
  out:insert(raw("\\bottomrule\n\\end{fittabular}%\n\\end{adjustbox}\\end{tabular}"))
  return pandoc.Plain(out)
end

local function fit_in_callout(tbl)
  local fitted = fit(tbl)
  if not fitted then return nil end
  -- \nointerlineskip: with double spacing LaTeX would let the table overlap the lines around it
  fitted.content:insert(1, raw("\\par\\nointerlineskip\\medskip{\\centering "))
  fitted.content:insert(raw("\\par}\\nointerlineskip\\medskip"))
  return fitted
end

local function fit_image(img)
  return { raw("\\adjustbox{" .. LIMITS .. "}{"), img, raw("}") }
end

return {
  { Meta = function(meta)
      fit_tables = meta["fit-tables"] ~= false
      fit_figures = meta["fit-figures"] ~= false
      if not (fit_tables or fit_figures) then return end
      quarto.doc.include_text("in-header",
        "\\usepackage{array,booktabs,adjustbox}\n"
        -- sn-jnl wraps tables in threeparttable, which patches \tabular and must see it at the
        -- outer level. The scaled table uses the unpatched copy \fittabular inside it.
        .. "\\AtBeginDocument{\\let\\fittabular\\tabular\\let\\endfittabular\\endtabular}")
    end },
  { Callout = function(callout)
      if not fit_tables then return nil end
      callout.content = pandoc.Blocks(callout.content):walk({ Table = fit_in_callout })
      return callout
    end },
  { FloatRefTarget = function(float)
      if float.type == "Figure" and fit_figures then
        float.content = pandoc.Blocks(float.content):walk({ Image = fit_image })
        return float
      end
      if float.type ~= "Table" or not fit_tables then return nil end
      if float.classes and float.classes:includes("longtable") then return nil end
      float.content = pandoc.Blocks(float.content):walk({ Table = fit })
      return float
    end },
}
