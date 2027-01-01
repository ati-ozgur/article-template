-- HTML output has one page per section, and Quarto prints the authors, abstract and
-- keywords on all of them. Keep them only on the first page (index.qmd).
-- PDF and Word are one document, where the input file is always index.qmd.

local ONLY_FIRST = {
  "author", "authors", "affiliations", "by-author", "by-affiliation", "abstract", "keywords",
}

function Meta(meta)
  if quarto.doc.is_format("html") and pandoc.path.filename(quarto.doc.input_file) ~= "index.qmd" then
    for _, key in ipairs(ONLY_FIRST) do
      meta[key] = nil
    end
    return meta
  end
end
