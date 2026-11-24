package com.example.orders.domain;

public record OrderRecord(String orderId, String tenantId, String status, int version) {
}
