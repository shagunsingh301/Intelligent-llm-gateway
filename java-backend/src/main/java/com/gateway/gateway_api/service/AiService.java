package com.gateway.gateway_api.service;

import com.gateway.gateway_api.dto.QueryRequest;
import com.gateway.gateway_api.dto.QueryResponse;

import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

@Service
public class AiService {

    private final RestClient restClient;

    public AiService(RestClient.Builder restClientBuilder) {
        this.restClient = restClientBuilder
                .baseUrl("http://127.0.0.1:8000")
                .build();
    }

    public QueryResponse askAI(QueryRequest request) {

        return restClient.post()
                .uri("/ask")
                .body(request)
                .retrieve()
                .body(QueryResponse.class);
    }
}