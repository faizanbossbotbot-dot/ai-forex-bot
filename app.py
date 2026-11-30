"""Minimal public signal page. No account data, secrets, or order endpoints are exposed."""
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


@app.after_request
def security_headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'no-referrer'
    response.headers['X-Frame-Options'] = 'DENY'
    return response


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/api/symbols')
def symbols():
    initialized = False
    try:
        import MetaTrader5 as mt5
        initialized = bool(mt5.initialize())
        if not initialized:
            return jsonify({'error': 'MT5 terminal is not connected.'}), 503
        found = mt5.symbols_get() or []
        result = []
        for item in found:
            info = mt5.symbol_info(item.name)
            tick = mt5.symbol_info_tick(item.name)
            if info and tick and info.trade_mode != mt5.SYMBOL_TRADE_MODE_DISABLED and tick.bid > 0 and tick.ask >= tick.bid:
                result.append(item.name)
        return jsonify({'symbols': sorted(set(result))})
    except Exception:
        return jsonify({'error': 'Could not read broker symbols. Check MT5 terminal.'}), 503
    finally:
        if initialized:
            try:
                mt5.shutdown()
            except Exception:
                pass


@app.route('/api/one-minute-signal', methods=['POST'])
def one_minute_signal():
    initialized = False
    try:
        import time
        import MetaTrader5 as mt5
        from one_minute_signal import calculate_m1_signal
        data = request.get_json(silent=True) or {}
        symbol = str(data.get('symbol', '')).strip().upper()[:40]
        if not symbol:
            return jsonify({'error': 'Select a broker symbol.'}), 400
        initialized = bool(mt5.initialize())
        if not initialized:
            return jsonify({'error': 'MT5 terminal is not connected.'}), 503
        info = mt5.symbol_info(symbol)
        if info is None:
            return jsonify({'error': 'Symbol is not available on this broker.'}), 404
        if not info.visible:
            if not mt5.symbol_select(symbol, True):
                return jsonify({'error': 'Broker could not enable this symbol.'}), 422
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return jsonify({'error': 'No live broker quote available.'}), 503
        # start_pos=1 deliberately excludes the still-forming M1 candle.
        rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 1, 120)
        if rates is None:
            return jsonify({'error': 'Broker has no completed M1 candle history for this symbol.'}), 503
        result = calculate_m1_signal(
            symbol, rates, tick.bid, tick.ask, info.point, info.digits,
            tick_time=getattr(tick, 'time', None), now=time.time()
        )
        return jsonify(result)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 422
    except Exception:
        return jsonify({'error': 'Signal unavailable. Check MT5 connection and broker data.'}), 503
    finally:
        if initialized:
            try:
                mt5.shutdown()
            except Exception:
                pass


if __name__ == '__main__':
    # Local use only by default. For a public server, use a production WSGI server.
    app.run(host='127.0.0.1', port=5000, debug=False)
