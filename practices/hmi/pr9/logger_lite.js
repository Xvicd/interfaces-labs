/* Минимальная реализация API js-Logger для автономной демонстрации */
(function (global) {
  'use strict';
  var LEVELS = { DEBUG: 10, INFO: 20, WARN: 30, ERROR: 40 };
  var names = { 10: 'DEBUG', 20: 'INFO', 30: 'WARN', 40: 'ERROR' };
  var threshold = LEVELS.DEBUG;
  var listeners = [];

  function emit(level, args) {
    if (level < threshold) return;
    var text = Array.prototype.slice.call(args).map(function (x) {
      return typeof x === 'object' ? JSON.stringify(x) : String(x);
    }).join(' ');
    var record = { level: level, name: names[level], text: text, time: new Date() };
    listeners.forEach(function (fn) { fn(record); });
    if (global.console && console.log) {
      var method = level >= LEVELS.ERROR ? 'error' : level >= LEVELS.WARN ? 'warn' : 'log';
      console[method]('[%s] %s', record.name, text);
    }
  }

  var Logger = {
    useDefaults: function () { threshold = LEVELS.DEBUG; },
    setLevel: function (level) { threshold = LEVELS[level] || level; },
    onRecord: function (fn) { listeners.push(fn); },
    debug: function () { emit(LEVELS.DEBUG, arguments); },
    info: function () { emit(LEVELS.INFO, arguments); },
    warn: function () { emit(LEVELS.WARN, arguments); },
    error: function () { emit(LEVELS.ERROR, arguments); }
  };

  global.Logger = Logger;
})(window);
