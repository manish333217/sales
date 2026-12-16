def test_websocket_connection_and_message_broadcast(client):
    with client.websocket_connect("/ws/realtime") as websocket:
        connection_message = websocket.receive_json()
        assert connection_message["type"] == "connection"
        assert connection_message["active_connections"] >= 1

        websocket.send_text("pytest ping")
        update_message = websocket.receive_json()

        assert update_message["type"] == "update"
        assert update_message["message"] == "pytest ping"
