-- Load each generated colorscheme in headless Neovim and read every group back.
-- Usage: nvim --headless --clean -l tools/check_neovim.lua <generated directory>
-- Exit 1 if a color has chroma, a cterm index is outside the gray set, a
-- terminal color is missing or hued, or text falls under 4.5:1.

local root = assert(arg[1], 'give the generated directory')
vim.opt.runtimepath:prepend(root)

local function channels(n)
  return math.floor(n / 65536) % 256, math.floor(n / 256) % 256, n % 256
end

local function luminance(n)
  local r, g, b = channels(n)
  local function linear(v)
    v = v / 255
    if v <= 0.04045 then return v / 12.92 end
    return ((v + 0.055) / 1.055) ^ 2.4
  end
  return 0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
end

local function contrast(a, b)
  local x, y = luminance(a), luminance(b)
  return (math.max(x, y) + 0.05) / (math.min(x, y) + 0.05)
end

local function gray(n)
  local r, g, b = channels(n)
  return r == g and g == b
end

-- Groups that set only a background, so any other group's text can sit on them.
local overlays = { 'CursorLine', 'CursorColumn', 'ColorColumn', 'Visual', 'MatchParen', 'DiffAdd', 'DiffChange' }
local failed = false

for _, name in ipairs({ 'clair', 'obscur' }) do
  vim.cmd.colorscheme(name)
  assert(vim.g.colors_name == name, 'colorscheme did not load: ' .. name)
  local normal = vim.api.nvim_get_hl(0, { name = 'Normal', link = false })
  local count, chroma, indexes = 0, {}, {}
  local lowest, where = math.huge, ''
  local function measure(fg, bg, label)
    local ratio = contrast(fg, bg)
    if ratio < lowest then lowest, where = ratio, label end
  end
  local texts = {}
  for group in pairs(vim.api.nvim_get_hl(0, {})) do
    local hl = vim.api.nvim_get_hl(0, { name = group, link = false, create = false })
    count = count + 1
    for _, key in ipairs({ 'fg', 'bg', 'sp' }) do
      if hl[key] and not gray(hl[key]) then chroma[#chroma + 1] = group .. '.' .. key end
    end
    for _, key in ipairs({ 'ctermfg', 'ctermbg' }) do
      local value = hl[key]
      if value and value ~= 16 and value < 231 then indexes[#indexes + 1] = group .. '.' .. key end
    end
    if hl.fg or hl.bg then
      local fg, bg = hl.fg or normal.fg, hl.bg or normal.bg
      -- A blended shadow draws no text.
      if not hl.blend or hl.blend == 0 then
        if hl.reverse then fg, bg = bg, fg end
        if hl.fg then
          measure(fg, bg, group)
          if not hl.bg then texts[group] = fg end
        end
      end
    end
  end
  for _, overlay in ipairs(overlays) do
    local bg = assert(vim.api.nvim_get_hl(0, { name = overlay, link = false }).bg, overlay)
    for group, fg in pairs(texts) do
      measure(fg, bg, group .. ' on ' .. overlay)
    end
  end
  local terminal = 0
  for index = 0, 15 do
    local value = vim.g['terminal_color_' .. index]
    if value and gray(tonumber(value:sub(2), 16)) then terminal = terminal + 1 end
  end
  print(string.format('%s: %d groups, %d with chroma, %d cterm outside grays, %d gray terminal colors, lowest contrast %.3f (%s)',
    name, count, #chroma, #indexes, terminal, lowest, where))
  for _, entry in ipairs(chroma) do print('  chroma ' .. entry) end
  for _, entry in ipairs(indexes) do print('  cterm ' .. entry) end
  if #chroma > 0 or #indexes > 0 or terminal ~= 16 or lowest < 4.5 then failed = true end
end

os.exit(failed and 1 or 0)
