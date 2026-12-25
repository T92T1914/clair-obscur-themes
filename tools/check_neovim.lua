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

-- Neovim stacks foreground groups on these bars, which set a foreground of their own.
local bars = { 'StatusLine', 'StatusLineNC', 'WinBar', 'WinBarNC' }
-- The scrollbar thumb is a block with no text on it.
local textless = { PmenuThumb = true }

-- The color of a cterm index among 16, 231 and the gray ramp.
local function cterm_rgb(index)
  local value = index == 16 and 0 or index == 231 and 255 or 8 + 10 * (index - 232)
  return value * 65793
end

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
  -- 24 bit colors and the cterm fallback are read the same way.
  local layers = {
    { suffix = '', fg = 'fg', bg = 'bg', color = function(n) return n end },
    { suffix = ' cterm', fg = 'ctermfg', bg = 'ctermbg', color = cterm_rgb },
  }
  -- Every foreground that sets no background can sit on a group that only
  -- sets one, so both lists are read from the groups themselves.
  for _, layer in ipairs(layers) do
    layer.texts, layer.overlays = { Normal = layer.color(normal[layer.fg]) }, {}
    for _, bar in ipairs(bars) do
      local bg = vim.api.nvim_get_hl(0, { name = bar, link = false })[layer.bg]
      layer.overlays[bar] = layer.color(bg or normal[layer.bg])
    end
  end
  for group in pairs(vim.api.nvim_get_hl(0, {})) do
    local hl = vim.api.nvim_get_hl(0, { name = group, link = false, create = false })
    count = count + 1
    for _, key in ipairs({ 'fg', 'bg', 'sp' }) do
      if hl[key] and not gray(hl[key]) then chroma[#chroma + 1] = group .. '.' .. key end
    end
    local outside = false
    for _, key in ipairs({ 'ctermfg', 'ctermbg' }) do
      local value = hl[key]
      if value and value ~= 16 and value < 231 then
        indexes[#indexes + 1] = group .. '.' .. key
        outside = true
      end
    end
    for _, layer in ipairs(layers) do
      -- An index outside the grays has already failed and has no value here.
      if layer.suffix == '' or not outside then
        local own_fg = hl[layer.fg] and layer.color(hl[layer.fg])
        local own_bg = hl[layer.bg] and layer.color(hl[layer.bg])
        if own_fg then
          local fg, bg = own_fg, own_bg or layer.color(normal[layer.bg])
          if hl.reverse then fg, bg = bg, fg end
          measure(fg, bg, group .. layer.suffix)
          if not own_bg then layer.texts[group] = fg end
        elseif own_bg and not textless[group] and (not hl.blend or hl.blend == 0) then
          -- A blended shadow holds no text.
          layer.overlays[group] = own_bg
        end
      end
    end
  end
  for _, layer in ipairs(layers) do
    for overlay, bg in pairs(layer.overlays) do
      for group, fg in pairs(layer.texts) do
        measure(fg, bg, group .. ' on ' .. overlay .. layer.suffix)
      end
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
