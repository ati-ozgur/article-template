-- Turkish case suffixes after cross-references (only when `lang: tr`).
--
--   Tablo [-@tbl-x]'deki   ->  Tablo 4'teki, Tablo 6'daki, Tablo 7'deki, ...
--
-- The typed suffix only says which case is meant; its spelling is rebuilt from the way the
-- number is read aloud. Unknown suffixes are kept, with a warning.
-- HTML and Word: Quarto has already written the number, so the suffix is replaced here.
-- LaTeX: only LaTeX knows the number (\ref), so \trsuffix{label}{case}{typed suffix} looks it
-- up while compiling. Both use the readings in turkish-suffix-words.json.
-- Must run after Quarto has resolved the references: `at: post-quarto` in _quarto.yml.

local is_latex = quarto.doc.is_format("latex")
local active = false
local used = false -- was \trsuffix written?

-- Suffix patterns: D = d/t, A = e/a, I = i/ı/u/ü, (y)/(n) = only after a vowel.
-- `typed` lists extra buffer letters that are accepted in the source, e.g. 'ndeki.
local FORMS = {
  { name = "loc",    pattern = "DA",    buffer = "", typed = "n" },  -- 4'te
  { name = "locki",  pattern = "DAki",  buffer = "", typed = "n" },  -- 4'teki
  { name = "loccop", pattern = "DAdIr", buffer = "", typed = "n" },  -- 4'tedir
  { name = "abl",    pattern = "DAn",   buffer = "", typed = "n" },  -- 4'ten
  { name = "gen",    pattern = "In",    buffer = "n" },              -- 4'ün, 6'nın
  { name = "dat",    pattern = "A",     buffer = "y" },              -- 4'e, 6'ya
  { name = "acc",    pattern = "I",     buffer = "y" },              -- 4'ü, 6'yı
  { name = "ins",    pattern = "lA",    buffer = "y" },              -- 4'le, 6'yla
}

-- vowel -> { A, I }
local HARMONY = {
  ["e"] = { "e", "i" }, ["i"] = { "e", "i" }, ["ö"] = { "e", "ü" }, ["ü"] = { "e", "ü" },
  ["a"] = { "a", "ı" }, ["ı"] = { "a", "ı" }, ["o"] = { "a", "u" }, ["u"] = { "a", "u" },
}
local HARD = { ["f"] = true, ["s"] = true, ["t"] = true, ["k"] = true, ["ç"] = true,
  ["ş"] = true, ["h"] = true, ["p"] = true }

local function build(form, word)
  local last, A, I
  for _, code in utf8.codes(word) do
    last = utf8.char(code)
    if HARMONY[last] then A, I = HARMONY[last][1], HARMONY[last][2] end
  end
  if form.name == "loccop" then I = HARMONY[A][2] end -- follows the vowel of -de/-da
  local suffix = form.pattern:gsub("[DAI]", { D = HARD[last] and "t" or "d", A = A, I = I })
  return (HARMONY[last] and form.buffer or "") .. suffix
end

-- Every spelling an author may type -> form
local PARSE = {}
for _, form in ipairs(FORMS) do
  for _, buffer in ipairs({ "", form.buffer, form.typed or "" }) do
    for _, D in ipairs({ "d", "t" }) do
      for _, A in ipairs({ "e", "a" }) do
        for _, I in ipairs({ "i", "ı", "u", "ü" }) do
          PARSE[buffer .. form.pattern:gsub("[DAI]", { D = D, A = A, I = I })] = form
        end
      end
    end
  end
end

local words -- key ("4", "60", "A") -> how it is read
local function load_words()
  local path = quarto.utils.resolve_path("turkish-suffix-words.json")
  local file = assert(io.open(path, "r"), "turkish-suffix.lua: cannot open " .. path)
  local data = quarto.json.decode(file:read("a"))
  file:close()
  words = {}
  for _, group in pairs(data) do
    for key, word in pairs(group) do words[key] = word end
  end
end

local ROMAN = { I = 1, V = 5, X = 10, L = 50, C = 100, D = 500, M = 1000 }
local function from_roman(s)
  if s:match("[^IVXLCDM]") then return nil end
  local total, previous = 0, 0
  for char in s:reverse():gmatch(".") do
    local value = ROMAN[char]
    total = value < previous and total - value or total + value
    previous = math.max(previous, value)
  end
  return tostring(total)
end

local function number_key(digits)
  local digit, zeros = digits:match("([1-9])(0*)$")
  if not digit then return "0" end
  if #zeros >= 3 then return "1000" end
  if #zeros == 2 then return "100" end
  return digit .. zeros
end

-- Key of the last part of a printed number: "4.5" -> 5, "A.1" -> 1, "Ek A" -> A, "III" -> 3.
-- A lone I, V or X is a Roman numeral; other single letters are letters.
-- The LaTeX code below follows the same rules.
local function key_of(label)
  local digits = label:match("(%d+)%W*$")
  if digits then return number_key(digits) end
  local letters = label:match("(%a+)%W*$")
  if not letters then return nil end
  local alone = label:gsub("\u{a0}", " "):match("%S+$") == letters
  if #letters > 1 or (alone and letters:match("^[IVX]$")) then
    local number = from_roman(letters:upper())
    return number and number_key(number)
  end
  return letters == "i" and "i" or letters:upper()
end

-- Splits "’teki)." into apostrophe, suffix letters, rest. nil without apostrophe + letter.
local function split(text)
  local apostrophe, suffix, rest = nil, "", ""
  for _, code in utf8.codes(text) do
    local char = utf8.char(code)
    if not apostrophe then
      if char ~= "'" and char ~= "’" then return nil end
      apostrophe = char
    elseif rest == "" and (char:match("^%a$") or (code >= 0xC0 and code <= 0x17F)) then
      suffix = suffix .. char
    else
      rest = rest .. char
    end
  end
  if suffix == "" then return nil end
  return apostrophe, suffix, rest
end

-- The cross-reference at the end of an inline: label id and printed text (nil in LaTeX).
local function reference(el)
  if el.t == "RawInline" then
    local id = el.format == "latex" and el.text:match("^\\ref{([^}]+)}$")
    if id then return id, nil end
  elseif el.t == "Link" and el.classes:includes("quarto-xref") then
    return (el.target:gsub("^.*#", "")), pandoc.utils.stringify(el)
  elseif el.t == "Strong" or el.t == "Emph" or el.t == "Span" then
    local last = el.content[#el.content]
    if last then return reference(last) end
  end
end

local function is_unresolved(el)
  local found = false
  pandoc.Inlines({ el }):walk({ Span = function(span)
    if span.classes:includes("quarto-unresolved-ref") then found = true end
  end })
  return found
end

local function warn(id, suffix, why)
  quarto.log.warning(string.format("turkish-suffix: %s after @%s: '%s (kept as typed)", why, id, suffix))
end

-- "@tbl-x'de 'word'" is read by Pandoc as one quotation starting at 'de. A quotation cannot
-- start directly after a reference, so turn it back into an apostrophe and the inner text.
local function unquote(inlines)
  local out = pandoc.Inlines({})
  for i, el in ipairs(inlines) do
    if el.t == "Quoted" and el.quotetype == "SingleQuote" and i > 1 and reference(inlines[i - 1])
      and el.content[1] and el.content[1].t == "Str" then
      local content = el.content:clone()
      content[1] = pandoc.Str("’" .. content[1].text)
      for j = 2, #content do
        if content[j].t == "Str" and content[j - 1].t == "Space" then
          content[j] = pandoc.Str((content[j].text:gsub("^’", "‘")))
        end
      end
      out:extend(content)
      out:insert(pandoc.Str("’"))
    else
      out:insert(el)
    end
  end
  return out
end

local function fix(inlines)
  if not active then return nil end
  inlines = unquote(inlines)
  local out, changed = pandoc.Inlines({}), false
  for i, el in ipairs(inlines) do
    local previous = inlines[i - 1]
    local id, printed
    if el.t == "Str" and previous then id, printed = reference(previous) end
    local apostrophe, suffix, rest
    if id then apostrophe, suffix, rest = split(el.text) end
    if not suffix then
      out:insert(el)
    else
      local form = PARSE[suffix]
      local key = printed and key_of(printed)
      if not form then
        warn(id, suffix, "unknown suffix")
        out:insert(el)
      elseif not printed and is_latex then
        out:insert(pandoc.Str(apostrophe))
        out:insert(pandoc.RawInline("latex",
          string.format("\\trsuffix{%s}{%s}{%s}", id, form.name, suffix)))
        if rest ~= "" then out:insert(pandoc.Str(rest)) end
        changed, used = true, true
      elseif is_unresolved(previous) or not words[key] then
        warn(id, suffix, "number not known")
        out:insert(el)
      else
        out:insert(pandoc.Str(apostrophe .. build(form, words[key]) .. rest))
        changed = true
      end
    end
  end
  if changed then return out end
end

-- LaTeX side: the same rules as key_of(), applied to the number stored by \label.
-- @TABLE@: one \__trsuffix_add:nn line per group of numbers that take the same suffixes.
local LATEX = [[
% Turkish case suffixes after \ref, see filters/turkish-suffix.lua
\ExplSyntaxOn
\str_new:N \l__trsuffix_label_str
\str_new:N \l__trsuffix_run_str
\str_new:N \l__trsuffix_key_str
\seq_new:N \l__trsuffix_seq
\cs_generate_variant:Nn \regex_extract_once:nnNTF { nV }
\cs_generate_variant:Nn \regex_match:nnTF { nV }
\cs_generate_variant:Nn \str_case:nnF { nv }
\cs_new_protected:Npn \__trsuffix_add:nn #1#2
  { \clist_map_inline:nn {#1} { \tl_gclear_new:c { g__trsuffix_##1_tl } \tl_gset:cn { g__trsuffix_##1_tl } {#2} } }
@TABLE@
\cs_new_protected:Npn \__trsuffix_number:n #1
  {
    \regex_extract_once:nnNTF { ([1-9])(0*)\Z } {#1} \l__trsuffix_seq
      {
        \str_set:Nx \l__trsuffix_run_str { \seq_item:Nn \l__trsuffix_seq { 3 } }
        \int_case:nnF { \str_count:N \l__trsuffix_run_str }
          {
            { 0 } { \str_set:Nx \l__trsuffix_key_str { \seq_item:Nn \l__trsuffix_seq { 2 } } }
            { 1 } { \str_set:Nx \l__trsuffix_key_str { \seq_item:Nn \l__trsuffix_seq { 2 } 0 } }
            { 2 } { \str_set:Nn \l__trsuffix_key_str { 100 } }
          }
          { \str_set:Nn \l__trsuffix_key_str { 1000 } }
      }
      { \str_set:Nn \l__trsuffix_key_str { 0 } }
  }
\cs_new_protected:Npn \__trsuffix_roman:n #1
  { \int_compare:nNnT { \int_from_roman:n {#1} } > 0 { \exp_args:Nx \__trsuffix_number:n { \int_from_roman:n {#1} } } }
\cs_new_protected:Npn \__trsuffix_find_key:
  {
    \str_clear:N \l__trsuffix_key_str
    \regex_extract_once:nVNTF { ([0-9]+|[A-Za-z]+)[^0-9A-Za-z]*\Z } \l__trsuffix_label_str \l__trsuffix_seq
      {
        \str_set:Nx \l__trsuffix_run_str { \seq_item:Nn \l__trsuffix_seq { 2 } }
        \regex_match:nVTF { \A[0-9] } \l__trsuffix_run_str
          { \exp_args:NV \__trsuffix_number:n \l__trsuffix_run_str }
          {
            \regex_match:nVTF { \A([IVX]|[A-Za-z]{2,})\Z } \l__trsuffix_label_str
              { \exp_args:NV \__trsuffix_roman:n \l__trsuffix_run_str }
              {
                \int_compare:nNnTF { \str_count:N \l__trsuffix_run_str } > 1
                  { \exp_args:NV \__trsuffix_roman:n \l__trsuffix_run_str }
                  { \str_set_eq:NN \l__trsuffix_key_str \l__trsuffix_run_str }
              }
          }
      }
      { }
  }
% #1 label, #2 case, #3 suffix as typed (used until the label is known)
\NewDocumentCommand \trsuffix { m m m }
  {
    \group_begin:
    \str_clear:N \l__trsuffix_key_str
    \cs_if_exist:cT { r@#1 }
      {
        \str_set:Nx \l__trsuffix_label_str { \tl_head:v { r@#1 } }
        \__trsuffix_find_key:
      }
    \tl_if_exist:cTF { g__trsuffix_ \l__trsuffix_key_str _tl }
      { \str_case:nvF {#2} { g__trsuffix_ \l__trsuffix_key_str _tl } {#3} }
      {#3}
    \group_end:
  }
\AtBeginDocument
  { \cs_if_exist:NT \pdfstringdefDisableCommands { \pdfstringdefDisableCommands { \def \trsuffix #1#2#3 {#3} } } }
\ExplSyntaxOff]]

local function latex_table()
  local groups, order = {}, {}
  local keys = {}
  for key in pairs(words) do
    keys[#keys + 1] = key
    if key:match("^[A-Z]$") and key ~= "I" then keys[#keys + 1] = key:lower() end
  end
  table.sort(keys)
  for _, key in ipairs(keys) do
    local word = words[key] or words[key:upper()]
    local cases = {}
    for _, form in ipairs(FORMS) do
      cases[#cases + 1] = "{" .. form.name .. "}{" .. build(form, word) .. "}"
    end
    local value = table.concat(cases)
    if not groups[value] then
      groups[value] = {}
      order[#order + 1] = value
    end
    table.insert(groups[value], key)
  end
  local lines = {}
  for _, value in ipairs(order) do
    lines[#lines + 1] = "\\__trsuffix_add:nn {" .. table.concat(groups[value], ",") .. "} {" .. value .. "}"
  end
  return table.concat(lines, "\n")
end

return {
  { Meta = function(meta)
      active = meta.lang ~= nil and pandoc.utils.stringify(meta.lang):lower():match("^tr") ~= nil
      if active then load_words() end
    end },
  { Inlines = fix },
  { Pandoc = function()
      if used then
        quarto.doc.include_text("in-header", (LATEX:gsub("@TABLE@\n", function() return latex_table() .. "\n" end)))
      end
    end },
}
