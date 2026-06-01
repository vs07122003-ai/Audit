import io
from main import app

def test_process_output_batch_normal(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.post('/process_output_batch', data={
        'manual_name[]': ['Normal User'],
        'manual_gst[]': ['GST12345'],
        'manual_date[]': ['2023-11-01'],
        'manual_invoice[]': ['INV001'],
        'amount[]': ['1000'],
        'status[]': ['active']
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.headers['Content-Type'] == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'

def test_process_output_batch_null_gst(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    # Mocking the export_output_to_excel function to inspect the data passed
    import main
    original_export = main.export_output_to_excel
    captured_data = []

    def mock_export(data_list, output_dir, filename="output.xlsx"):
        captured_data.extend(data_list)
        return original_export(data_list, output_dir, filename)

    main.export_output_to_excel = mock_export
    
    response = client.post('/process_output_batch', data={
        'manual_name[]': ['NULL User'],
        'manual_gst[]': ['NULL'],
        'manual_date[]': ['2023-11-01'],
        'manual_invoice[]': ['INV-NULL'],
        'amount[]': ['1000'],
        'status[]': ['active']
    }, follow_redirects=True)
    
    assert response.status_code == 200
    # Verify the NULL was converted to an empty string
    assert captured_data[0]['GST_Number'] == ''
    
    # Restore original function
    main.export_output_to_excel = original_export

def test_process_output_batch_cancelled(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.post('/process_output_batch', data={
        'manual_name[]': ['Cancelled User'],
        'manual_gst[]': ['GST999'],
        'manual_date[]': ['2023-11-05'],
        'manual_invoice[]': ['INV-CANC'],
        'amount[]': [''],
        'status[]': ['cancelled']
    }, follow_redirects=True)
    assert response.status_code == 200
    # This verifies that the IndexError fix (syncing status[] and is_cancelled_list) is working.

def test_process_batch_input(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    response = client.post('/process_batch', data={
        'manual_name[]': ['Input Party'],
        'manual_gst[]': ['INPUTGST123'],
        'manual_date[]': ['2023-10-01'],
        'manual_invoice[]': ['IN-001'],
        'amount[]': ['500'],
        'gst_type[]': ['exclusive'],
        'bill_type[]': ['cgst_sgst'],
        'save_party[]': ['false']
    }, follow_redirects=True)
    assert response.status_code == 200

def test_process_batch_input_null_gst(client):
    client.post('/login', data={'username': 'Signages Maker', 'password': '09022017'})
    import main
    original_export = main.export_to_excel
    captured_data = []

    def mock_export(data_list, output_dir, filename="input.xlsx"):
        captured_data.extend(data_list)
        return original_export(data_list, output_dir, filename)

    main.export_to_excel = mock_export
    
    response = client.post('/process_batch', data={
        'manual_name[]': ['Input NULL User'],
        'manual_gst[]': ['NULL'],
        'manual_date[]': ['2023-11-01'],
        'manual_invoice[]': ['IN-NULL'],
        'amount[]': ['500'],
        'gst_type[]': ['exclusive'],
        'bill_type[]': ['cgst_sgst'],
        'save_party[]': ['false']
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert captured_data[0]['GST_Number'] == ''
    
    main.export_to_excel = original_export
