/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   heap.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: yuhli <yuhli@student.42madrid.com>         +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/06/22 01:57:33 by yuhli             #+#    #+#             */
/*   Updated: 2026/06/22 01:57:33 by yuhli            ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

int	heap_init(t_heap *heap, int capacity)
{
	heap->items = malloc(sizeof(t_req *) * (capacity + 1));
	if (!heap->items)
		return (0);
	heap->size = 0;
	heap->capacity = capacity;
	return (1);
}

void	heap_destroy(t_heap *heap)
{
	free(heap->items);
	heap->items = NULL;
	heap->size = 0;
	heap->capacity = 0;
}

static int	req_cmp(t_sim *sim, t_req *a, t_req *b)
{
	if (sim->cfg.scheduler == POLICY_EDF)
	{
		if (a->deadline != b->deadline)
			return (a->deadline < b->deadline);
		return (a->coder->id > b->coder->id);
	}
	return (a->seq < b->seq);
}

int	heap_push(t_heap *heap, t_req *req)
{
	int		i;
	t_req	*tmp;
	t_sim	*sim;

	if (heap->size >= heap->capacity)
		return (0);
	sim = req->coder->sim;
	i = ++heap->size;
	heap->items[i] = req;
	while (i > 1 && req_cmp(sim, heap->items[i], heap->items[i / 2]))
	{
		tmp = heap->items[i];
		heap->items[i] = heap->items[i / 2];
		heap->items[i / 2] = tmp;
		i = i / 2;
	}
	return (1);
}

t_req	*heap_pop_raw(t_heap *heap, t_sim *sim)
{
	t_req	*top;
	t_req	*tmp;
	int		i;
	int		child;

	if (heap->size == 0)
		return (NULL);
	top = heap->items[1];
	heap->items[1] = heap->items[heap->size];
	heap->size--;
	i = 1;
	while (i * 2 <= heap->size)
	{
		child = i * 2;
		if (child < heap->size
			&& req_cmp(sim, heap->items[child + 1], heap->items[child]))
			child++;
		if (!req_cmp(sim, heap->items[child], heap->items[i]))
			break ;
		tmp = heap->items[i];
		heap->items[i] = heap->items[child];
		heap->items[child] = tmp;
		i = child;
	}
	return (top);
}
