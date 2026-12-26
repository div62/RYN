import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
void main() {
  runApp(const AgentApp());
}
class AgentApp extends StatelessWidget {
  const AgentApp({super.key});
  @override
  Widget build(BuildContext context) {
    return const MaterialApp(
      home: AgentScreen(),
    );
  }
}
class AgentScreen extends StatefulWidget {
  const AgentScreen({super.key});
  @override
  State<AgentScreen> createState() => _AgentScreenState();
}
class _AgentScreenState extends State<AgentScreen> {
  final _addressBox = TextEditingController(text: 'http://192.168.1.36:8000');
  final _tokenBox = TextEditingController();
  final _requestBox = TextEditingController();
  String _answer = '';
  bool _busy = false;
  Future<void> _send() async {
    setState(() {
      _busy = true;
      _answer = 'Sending...';
    });
    try {
      final response = await http.post(
        Uri.parse('${_addressBox.text.trim()}/ask'),
        headers: {
          'Content-Type': 'application/json',
          'X-Agent-Token': _tokenBox.text.trim(),
        },
        body: jsonEncode({'request': _requestBox.text.trim()}),
      );
      final data = jsonDecode(response.body);
      setState(() {
        _answer = response.statusCode == 200
            ? data['answer']
            : 'Error ${response.statusCode}: ${data['detail'] ?? response.body}';
      });
    } catch (error) {
      setState(() {
        _answer = 'Could not reach the laptop. Check the Wi-Fi and that the server is running.\n$error';
      });
    } finally {
      setState(() => _busy = false);
    }
  }
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Agent')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: ListView(
          children: [
            TextField(
              controller: _addressBox,
              decoration: const InputDecoration(labelText: 'Laptop address'),
            ),
            TextField(
              controller: _tokenBox,
              obscureText: true,
              decoration: const InputDecoration(labelText: 'Token'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: _requestBox,
              decoration: const InputDecoration(labelText: 'What do you want?'),
            ),
            const SizedBox(height: 12),
            ElevatedButton(
              onPressed: _busy ? null : _send,
              child: const Text('Send'),
            ),
            const SizedBox(height: 20),
            SelectableText(_answer),
          ],
        ),
      ),
    );
  }
}