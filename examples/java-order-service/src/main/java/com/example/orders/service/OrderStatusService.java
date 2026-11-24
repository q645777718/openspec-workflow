package com.example.orders.service;

import com.example.orders.domain.OrderEvent;
import com.example.orders.domain.OrderRecord;
import com.example.orders.repo.AuditRepository;
import com.example.orders.repo.OrderRepository;
import com.example.orders.repo.ProcessedEventRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class OrderStatusService {

    private final OrderRepository orders;
    private final ProcessedEventRepository processed;
    private final AuditRepository audit;
    private final ApplyInterceptor interceptor;

    public OrderStatusService(OrderRepository orders, ProcessedEventRepository processed,
                              AuditRepository audit, ApplyInterceptor interceptor) {
        this.orders = orders;
        this.processed = processed;
        this.audit = audit;
        this.interceptor = interceptor;
    }

    /**
     * Single transaction: lock order row, idempotency check, version guard, then
     * state + audit + processed marker. Any exception rolls back all three; the
     * consumer does not ack and the broker redelivers.
     *
     * Ordering is deliberate: state, audit, interceptor hook, then processed
     * marker. Without the transaction, a failure at the hook leaves state+audit
     * committed but no marker, so redelivery hits the stale-version branch and
     * writes a rejection audit -- observable by the rollback test.
     */
    @Transactional
    public ApplyResult applyEvent(OrderEvent event) {
        OrderRecord current = orders.findForUpdate(event.orderId());
        if (current == null) {
            audit.rejected(event, "order_missing");
            return ApplyResult.REJECTED_ORDER_MISSING;
        }
        if (processed.exists(event.eventId())) {
            return ApplyResult.DUPLICATE;
        }
        if (event.version() <= current.version()) {
            if (!processed.tryInsert(event.eventId(), event.orderId())) {
                return ApplyResult.DUPLICATE;
            }
            audit.rejected(event, "stale_version");
            return ApplyResult.REJECTED_STALE;
        }
        orders.updateStatus(event.orderId(), event.statusEnum().name(), event.version());
        audit.applied(event);
        interceptor.afterStateWrite(event, current);
        if (!processed.tryInsert(event.eventId(), event.orderId())) {
            // Lost an idempotency race: roll the transaction back instead of double-applying.
            throw new IllegalStateException("duplicate event marker: " + event.eventId());
        }
        return ApplyResult.APPLIED;
    }
}
