// A fixed sample for the headless workbench check. Keep the line numbers.
const limit = 4;

function describe(name, count) {
  if (count > limit) {
    return `${name} is past the limit`;
  }
  return 'within the limit';
}

export { describe };
