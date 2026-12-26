/* @meta {"vc":{"mac":{"type":"text","access":"rwc","config":{"name":"Inverter dongle MAC","persisted":true,"default_value":""}},"pin":{"type":"text","access":"rwc","config":{"name":"Inverter dongle PIN","persisted":false,"default_value":""}},"pair":{"type":"button","config":{"name":"Inverter dongle Pair"}},"status":{"type":"text","access":"rc","config":{"name":"Inverter dongle Status","persisted":false,"default_value":""}}}} */

/**
 * @title Victron A2 Inverter 12/250 BLE GATT probe
 * @description Lists GATT services and reads standard device information
 *   using BLE.Client on supported Shelly firmware 2.3.0 or later.
 * @status under development
 * @link https://github.com/orlin369/tucson-victron-powerbox/blob/main/shelly/victron-ble/inverter.shelly.js
 */

/**
 * A2 Inverter 12/250 (use the VE.Direct Bluetooth Smart dongle address)
 *
 * Managed role mac is a persisted Text input. Paste the BLE.Client.Scan
 * address, e.g. AA:BB:CC:DD:EE:FF,rs. A bare address defaults to public.
 * Keep the entire metadata comment on line one within 1024 characters.
 *
 * Managed roles: pin (visible, non-persistent six-digit Text), pair
 * (single press), status (read-only Text). Set mac first, then enter pin
 * and press Pair once. The script clears pin on submission. Use a trusted UI.
 * Startup and MAC edits request encrypted connections using stored bonds.
 * A successful bond starts discovery directly. No Victron control writes.
 * Only standard identity fields are read. Disconnect after each probe.
 *
 * @see https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/BLE/
 */

// ============================================================================
// CONFIGURATION
// ============================================================================

let CONFIG = {
  device: 'A2 Inverter 12/250 (use the VE.Direct Bluetooth Smart dongle address)',
  idleTimeoutMs: 60000
};

// ============================================================================
// STATE
// ============================================================================

let state = {
  mac: null,
  pin: null,
  pair: null,
  status: null,
  addr: '',
  pending: '',
  queue: [],
  index: 0
};

// ============================================================================
// HELPER FUNCTIONS
// ============================================================================

function report(message) {
  state.status.setValue(message);
  print(CONFIG.device, message);
}

function release() {
  Shelly.call('BLE.Client.Disconnect', {addr: state.addr}, function (r, code, msg) {
    if (code) report('Disconnect failed ' + code);
    else report('Disconnected after probe');
    finish();
  });
}

function readNext() {
  if (state.index >= state.queue.length) {
    release();
    return;
  }
  let item = state.queue[state.index++];
  Shelly.call('BLE.Client.Read', {addr: state.addr, handle: item.handle}, function (r, code, msg) {
    if (code) print('Read failed', item.handle, code, msg);
    else print(item.chr, 'hex', r.data);
    readNext();
  });
}

function discovered(r, code, msg) {
  if (code || !r || !r.results) {
    print('Discovery failed', code, msg);
    release();
    return;
  }
  for (let i = 0; i < r.results.length; i++) {
    let item = r.results[i];
    print(JSON.stringify(item));
    if (item.dsc || !(item.props & 2)) continue;
    // Read only standard device name, model, firmware and manufacturer.
    let id = item.chr.toLowerCase();
    if (id.length === 36 && id.slice(8) === '-0000-1000-8000-00805f9b34fb') id = id.slice(4, 8);
    if (id === '2a00' || id === '2a24' || id === '2a26' || id === '2a29') state.queue.push(item);
  }
  readNext();
}

function connected(r, code, msg) {
  if (code) {
    report(code === -109 ? 'Enter PIN and press Pair' : 'Connect failed ' + code);
    finish();
    return;
  }
  report('Connected, discovering');
  Shelly.call('BLE.Client.Discover', {addr: state.addr}, discovered);
}

function finish() {
  state.addr = '';
  if (state.pending) probe();
}

// ============================================================================
// MAIN LOGIC
// ============================================================================

function bonded(result, code) {
  if (code) {
    report('Pairing failed ' + code);
    finish();
    return;
  }
  print(CONFIG.device, 'Bond stored');
  connected(result, 0);
}

function probe() {
  report('Connecting');
  state.addr = state.pending;
  state.pending = '';
  state.queue = [];
  state.index = 0;
  Shelly.call('BLE.Client.Connect', {
    addr: state.addr,
    secure: true,
    idle_timeout_ms: CONFIG.idleTimeoutMs
  }, connected);
}

// ============================================================================
// EVENT HANDLERS
// ============================================================================

function readAddress() {
  let value = state.mac.getValue();
  if (!value) {
    report('Enter MAC');
    return;
  }
  value = value.toLowerCase();
  let suffix = value.slice(17);
  let valid = suffix === '' || suffix === ',p' || suffix === ',rs' ||
              suffix === ',rn' || suffix === ',rr';
  for (let i = 0; i < 17 && valid; i++) {
    let chars = i % 3 === 2 ? ':' : '0123456789abcdef';
    if (i >= value.length || chars.indexOf(value.slice(i, i + 1)) < 0) valid = false;
  }
  if (!valid) {
    report('Invalid MAC');
    return;
  }
  // An untyped MAC is treated as public. Keep the active session address stable.
  return value.slice(0, 17) + (suffix || ',p');
}

function updateAddress() {
  state.pin.setValue('');
  state.pending = readAddress() || '';
  if (state.pending && !state.addr) probe();
}

function pairDevice() {
  let text = state.pin.getValue() || '';
  state.pin.setValue('');
  if (state.addr) {
    report('Busy, re-enter PIN after probe');
    return;
  }
  let address = readAddress();
  if (!address) return;
  let pin = 0;
  let valid = text.length === 6;
  for (let i = 0; valid && i < 6; i++) {
    let digit = '0123456789'.indexOf(text.slice(i, i + 1));
    valid = digit >= 0;
    pin = pin * 10 + digit;
  }
  if (!valid) {
    report('Enter six PIN digits');
    return;
  }
  state.addr = address;
  state.queue = [];
  state.index = 0;
  report('Pairing');
  Shelly.call('BLE.Client.Bond', {
    addr: address,
    pin: pin,
    idle_timeout_ms: CONFIG.idleTimeoutMs
  }, bonded);
}

// ============================================================================
// INITIALIZATION
// ============================================================================

function init() {
  if (typeof Script !== 'undefined' && typeof Script.getVcHandle === 'function') {
    state.mac = Script.getVcHandle('mac');
    state.pin = Script.getVcHandle('pin');
    state.pair = Script.getVcHandle('pair');
    state.status = Script.getVcHandle('status');
  }
  if (state.mac && state.pin && state.pair && state.status) {
    state.pair.on('single_push', pairDevice);
    state.mac.on('change', updateAddress);
    updateAddress();
  } else {
    print(CONFIG.device, 'managed components unavailable, check firmware');
  }
}

init();
