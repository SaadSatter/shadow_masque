"""Compact controls reuse the input-verified instructions, without the long rules section."""
from test_pt9_help_panel import _node


def test_compact_controls_cover_each_existing_action_and_both_key_sets():
    html = _node('K.helpHtml(true)')
    data = _node('K.HELP')
    for row in data['controls']:
        assert row['name'] in html
    for group in ('Movement and navigation', 'Jumping and flipping', 'Sword combat',
                  'Sword throwing', 'Kicks, sweeps and dive kicks',
                  'Disguising and environmental interactions'):
        assert group in html
    assert 'WASD set' in html and 'Arrow set' in html
    assert '<h3>Rules</h3>' not in html
    assert 'During a flip, press F to dive kick.' in html
    assert 'Up or Down may remain held' in html
    assert 'Vertical hops do not support dive kicks' in html
    assert 'On the ground, with a drawn sword' in html
    assert 'With sword drawn: raise stance' in html
    assert 'Throws at your current stance height' in html
