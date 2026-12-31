-- The project is a Quarto book only so that the sections can be listed in _quarto.yml.
-- Remove the LaTeX that Quarto adds for books and that changes the article's layout:
--   \markboth{Title}{Title} after unnumbered headings: replaces the journal class's
--     own running heads (authors / short title)
--   \bookmarksetup{startatroot} before each section: shifts spacing in some classes
-- Must run after Quarto's own filters: `at: post-finalize` in _quarto.yml.

local function remove_book_latex(el)
  local first = el.content[1]
  if first and first.t == "RawInline" and first.format == "latex"
    and (first.text:match("^\\markboth{") or first.text:match("^\\bookmarksetup{startatroot}")) then
    return {}
  end
end

return { { Plain = remove_book_latex, Para = remove_book_latex } }
