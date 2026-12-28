package com.gateway.gateway_api.controller;

import com.gateway.gateway_api.dto.QueryRequest;
import com.gateway.gateway_api.dto.QueryResponse;
import com.gateway.gateway_api.service.AiService;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class QueryController {

    private final AiService aiService;

    public QueryController(AiService aiService) {
        this.aiService = aiService;
    }

    @PostMapping("/ask")
    public QueryResponse askQuestion(@RequestBody QueryRequest request) {
        return aiService.askAI(request);
    }
}