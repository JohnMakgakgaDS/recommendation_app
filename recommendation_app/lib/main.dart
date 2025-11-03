import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';

void main() => runApp(const CFRecommendationApp());

class CFRecommendationApp extends StatefulWidget {
  const CFRecommendationApp({super.key});

  @override
  CFRecommendationAppState createState() => CFRecommendationAppState();
}

class CFRecommendationAppState extends State<CFRecommendationApp> {
  final TextEditingController _controller = TextEditingController();
  List<String> recommendations = [];
  bool isLoading = false;
  String? error;

  Future<void> fetchRecommendations(String userId) async {
    if (userId.isEmpty) {
      setState(() => error = 'Please enter a user ID');
      return;
    }

    setState(() {
      isLoading = true;
      recommendations = [];
      error = null;
    });

    final url = Uri.parse('http://localaddress:5000/recommend'); // Use your computer's IP if real device

    try {
      final response = await http
          .post(
            url,
            headers: {"Content-Type": "application/json"},
            body: json.encode({'user_id': userId}),
          )
          .timeout(const Duration(seconds: 5));

      print('Status code: ${response.statusCode}');
      print('Response body: ${response.body}');

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (data['recommendations'] != null) {
          setState(() {
            recommendations = List<String>.from(data['recommendations']);
          });
        } else {
          setState(() {
            error = 'Invalid response from server';
          });
        }
      } else {
        setState(() {
          error = 'Server error: ${response.statusCode}';
        });
      }
    } catch (e) {
      print('Request failed: $e');
      setState(() {
        error =
            'Unable to connect to server. Make sure Flask backend is running.';
      });
    } finally {
      setState(() => isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: Scaffold(
        appBar: AppBar(title: const Text('Collaborative Filtering Recommender')),
        body: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            children: [
              TextField(
                controller: _controller,
                decoration: const InputDecoration(
                  labelText: 'Enter user ID (1–4)',
                  border: OutlineInputBorder(),
                ),
                keyboardType: TextInputType.number,
              ),
              const SizedBox(height: 10),
              ElevatedButton(
                onPressed: () => fetchRecommendations(_controller.text),
                child: const Text('Get Recommendations'),
              ),
              const SizedBox(height: 20),
              if (isLoading)
                const CircularProgressIndicator()
              else if (error != null)
                Text(error!, style: const TextStyle(color: Colors.red))
              else if (recommendations.isNotEmpty)
                Expanded(
                  child: ListView.builder(
                    itemCount: recommendations.length,
                    itemBuilder: (context, index) {
                      return ListTile(
                        leading: const Icon(Icons.movie),
                        title: Text(recommendations[index]),
                      );
                    },
                  ),
                )
              else
                const Text('No recommendations yet'),
            ],
          ),
        ),
      ),
    );
  }
}
