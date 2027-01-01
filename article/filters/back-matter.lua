-- Back-matter sections written once as fenced divs:
--
--   ::: {.credit}
--   **Author 1:** Conceptualization, Software. ...
--   :::
--
--   ::: {.competing-interests}
--   The authors declare ...
--   :::
--
--   ::: {.data-availability}
--   The data and code are available at ...
--   :::
--
--   ::: {.acknowledgements}
--   We thank ...
--   :::
--
--   ::: {.funding}
--   This work was supported by ...
--   :::
--
--   ::: {.ai-declaration}
--   During the preparation of this work the authors used ...
--   :::
--
-- Sage (sagej.cls) has its own environments for some of them (`sage` below), which add
-- the heading themselves. All others get an unnumbered section heading followed by the text.

local sections = {
  credit = { title = "CRediT authorship contribution statement" },
  ["competing-interests"] = { title = "Declaration of competing interest", sage = "dci" },
  ["data-availability"] = { title = "Data availability" },
  acknowledgements = { title = "Acknowledgements", sage = "acks" },
  funding = { title = "Funding", sage = "funding" },
  ["ai-declaration"] = {
    title = "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process",
  },
}

local documentclass = ""

local function meta(m)
  if m.documentclass then
    documentclass = pandoc.utils.stringify(m.documentclass)
  end
end

local function div(el)
  for class, spec in pairs(sections) do
    if el.classes:includes(class) then
      if spec.sage and quarto.doc.is_format("latex") and documentclass == "sagej" then
        local blocks = pandoc.List({ pandoc.RawBlock("latex", "\\begin{" .. spec.sage .. "}") })
        blocks:extend(el.content)
        blocks:insert(pandoc.RawBlock("latex", "\\end{" .. spec.sage .. "}"))
        return blocks
      end
      local blocks = pandoc.List({
        pandoc.Header(1, spec.title, pandoc.Attr("sec-" .. class, { "unnumbered" })),
      })
      blocks:extend(el.content)
      return blocks
    end
  end
end

return {
  { Meta = meta },
  { Div = div },
}
